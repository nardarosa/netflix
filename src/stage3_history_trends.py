"""
ETAPA 3: Evolución histórica del alcance internacional por era tecnológica.
Mide, por era (VHS, DVD, streaming temprano, SVOD global) y origen (anglo vs. no anglo), cuántas regiones
registra cada título en `title.akas` y cuánto aparece en el Top 10 de Netflix.
"""

from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import PARQUET_FILES, RAW_DATASETS, REPORTS_DIR, TECH_ERAS


def weekly_slots_by_origin() -> dict:
    """
    Cuenta LUGARES SEMANALES (apariciones) en los Top 10 por país de Netflix, año a año, separando contenido
    anglo (origen US/GB) de no anglo. Un lugar = un título en el ranking de un país en una semana. Es distinto de
    contar títulos distintos: un título que dura 10 semanas en 30 países ocupa 300 lugares.

    El origen sale de cruzar el nombre del título con el catálogo maestro (mismo cruce que el resto del proyecto).
    Los títulos que no cruzan se reportan aparte como "sin origen" y no entran en el porcentaje.
    """
    master = pd.read_parquet(PARQUET_FILES["master"], columns=["primaryTitle", "domestic_region", "in_netflix_top10"])
    master = master[master["in_netflix_top10"] == 1].copy()
    master["t"] = master["primaryTitle"].str.strip().str.lower()
    origin_by_title = master.drop_duplicates("t").set_index("t")["domestic_region"]

    rows = pd.read_csv(RAW_DATASETS["netflix_countries"], sep="\t", usecols=["week", "show_title"])
    rows["week"] = pd.to_datetime(rows["week"])
    rows["year"] = rows["week"].dt.year
    region = rows["show_title"].str.strip().str.lower().map(origin_by_title)
    rows["origen"] = np.where(region.isna(), "sin_origen", np.where(region.isin(["US", "GB"]), "anglo", "no_anglo"))

    by_year = []
    for year, d in rows.groupby("year"):
        n = len(d)
        n_an, n_na = int((d["origen"] == "anglo").sum()), int((d["origen"] == "no_anglo").sum())
        n_unk = n - n_an - n_na
        by_year.append({
            "year": int(year), "weeks": int(d["week"].nunique()), "first_week": d["week"].min().date().isoformat(),
            "last_week": d["week"].max().date().isoformat(), "slots": n, "anglo": n_an, "no_anglo": n_na,
            "sin_origen": n_unk,
            "pct_no_anglo_con_origen": round(100.0 * n_na / max(1, n_an + n_na), 1),
            "pct_no_anglo_sobre_total": round(100.0 * n_na / max(1, n), 1),
            "pct_sin_origen": round(100.0 * n_unk / max(1, n), 1),
        })
    return {
        "first_week": rows["week"].min().date().isoformat(),
        "last_week": rows["week"].max().date().isoformat(),
        "total_slots": int(len(rows)),
        "by_year": by_year,
    }

def analyze_historical_trends() -> pd.DataFrame:
    """
    Agrupa los títulos del catálogo maestro por era tecnológica y origen cultural (Anglo vs No-Anglo),
    calculando la mediana de alcance regional, tasa de spillover y validación en Netflix Top 10.
    """
    master_p = PARQUET_FILES["master"]
    print(f"\n[Etapa 3] Analizando tendencias históricas en {master_p.name}...")
    
    con = duckdb.connect()
    
    era_case = "CASE "
    for era in TECH_ERAS:
        era_case += f"WHEN startYear BETWEEN {era['start']} AND {era['end']} THEN '{era['label']}' "
    era_case += "ELSE 'Other' END"
    
    query = f"""
    WITH categorized AS (
        SELECT 
            tconst,
            primaryTitle,
            startYear,
            genres,
            num_regiones,
            num_idiomas,
            domestic_region,
            bayesian_rating,
            numVotes,
            in_netflix_top10,
            netflix_horas_vistas,
            {era_case} AS tech_era,
            CASE 
                WHEN domestic_region IN ('US', 'GB') THEN 'Anglo (US/UK)'
                WHEN domestic_region = 'UNKNOWN' THEN 'Desconocido'
                ELSE 'Non-Anglo (Regional)'
            END AS market_type
        FROM '{master_p.as_posix()}'
        WHERE tech_era != 'Other'
    )
    SELECT 
        tech_era,
        market_type,
        COUNT(*) AS total_titulos,
        ROUND(AVG(bayesian_rating), 2) AS rating_bayesiano_medio,
        ROUND(MEDIAN(num_regiones), 1) AS mediana_regiones,
        ROUND(AVG(num_regiones), 2) AS media_regiones,
        ROUND(AVG(CASE WHEN num_regiones >= 5 THEN 1.0 ELSE 0.0 END) * 100, 2) AS pct_spillover_5plus,
        ROUND(AVG(CASE WHEN num_regiones >= 10 THEN 1.0 ELSE 0.0 END) * 100, 2) AS pct_spillover_10plus,
        SUM(in_netflix_top10) AS titulos_en_netflix_top10,
        ROUND(SUM(netflix_horas_vistas) / 1000000.0, 1) AS millones_horas_vistas_netflix
    FROM categorized
    WHERE market_type != 'Desconocido'
    GROUP BY tech_era, market_type
    ORDER BY tech_era, market_type;
    """
    
    trends_df = con.execute(query).df()
    era_order = {era["label"]: i for i, era in enumerate(TECH_ERAS)}
    trends_df = (
        trends_df.assign(_ord=trends_df["tech_era"].map(era_order))
        .sort_values(["_ord", "market_type"]).drop(columns="_ord").reset_index(drop=True)
    )

    # Calcular baseline global
    baseline = con.execute(f"""
        SELECT 
            COUNT(*) AS total_global,
            ROUND(AVG(bayesian_rating), 2) AS baseline_rating,
            ROUND(MEDIAN(num_regiones), 1) AS baseline_mediana_regiones,
            ROUND(AVG(CASE WHEN num_regiones >= 5 THEN 1.0 ELSE 0.0 END) * 100, 2) AS baseline_spillover,
            SUM(in_netflix_top10) AS total_netflix_titles
        FROM '{master_p.as_posix()}'
    """).df()
    con.close()

    report_md = f"""# Análisis histórico de alcance regional por era tecnológica (Etapa 3)

Nota: "regiones" = cantidad de regiones con título registrado en `title.akas` de IMDb. Es un indicador de
distribución internacional, no de audiencia.

### Línea base del catálogo analizado
- **Rating bayesiano medio:** {baseline.loc[0, 'baseline_rating']}
- **Mediana de regiones por título:** {baseline.loc[0, 'baseline_mediana_regiones']}
- **Títulos con >= 5 regiones:** {baseline.loc[0, 'baseline_spillover']}%
- **Títulos que aparecen en el Top 10 de Netflix:** {int(baseline.loc[0, 'total_netflix_titles']):,}

### Evolución por era tecnológica y origen

| Era tecnológica | Segmento | Títulos | Rating bayesiano | Mediana regiones | >= 5 regiones | >= 10 regiones | Títulos en Top 10 Netflix | Horas vistas Netflix (M) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
"""
    for _, row in trends_df.iterrows():
        report_md += f"| {row['tech_era']} | {row['market_type']} | {int(row['total_titulos']):,} | {row['rating_bayesiano_medio']} | {row['mediana_regiones']} | {row['pct_spillover_5plus']}% | {row['pct_spillover_10plus']}% | {int(row['titulos_en_netflix_top10']):,} | {row['millones_horas_vistas_netflix']} M |\n"

    # Hallazgos calculados a partir de la tabla (sin números escritos a mano)
    def _cell(era_label: str, segment: str, col: str):
        sub = trends_df[(trends_df["tech_era"] == era_label) & (trends_df["market_type"] == segment)]
        return sub.iloc[0][col] if len(sub) else float("nan")

    first_era, prev_era, last_era = TECH_ERAS[0]["label"], TECH_ERAS[-2]["label"], TECH_ERAS[-1]["label"]
    NA, AN = "Non-Anglo (Regional)", "Anglo (US/UK)"
    na_med_last = _cell(last_era, NA, "mediana_regiones")
    na_med_prev = _cell(prev_era, NA, "mediana_regiones")
    na_sp_last = _cell(last_era, NA, "pct_spillover_5plus")
    na_sp_prev = _cell(prev_era, NA, "pct_spillover_5plus")
    an_sp_last = _cell(last_era, AN, "pct_spillover_5plus")
    na_sp_first = _cell(first_era, NA, "pct_spillover_5plus")
    an_sp_first = _cell(first_era, AN, "pct_spillover_5plus")
    na_10_last = _cell(last_era, NA, "pct_spillover_10plus")
    an_10_last = _cell(last_era, AN, "pct_spillover_10plus")
    na_top10_last = int(_cell(last_era, NA, "titulos_en_netflix_top10"))
    an_top10_last = int(_cell(last_era, AN, "titulos_en_netflix_top10"))
    na_hours_last = _cell(last_era, NA, "millones_horas_vistas_netflix")
    an_hours_last = _cell(last_era, AN, "millones_horas_vistas_netflix")

    report_md += f"""
### Hallazgos (calculados desde la tabla)
1. **{last_era}:** el contenido no anglosajón llega a una mediana de **{na_med_last:g} regiones**
   (vs. {na_med_prev:g} en {prev_era}) y el **{na_sp_last}%** de sus títulos supera las 5 regiones
   (vs. {na_sp_prev}% en la era anterior). En el Top 10 de Netflix aporta {na_top10_last:,} títulos y
   {na_hours_last:,.1f} M de horas, contra {an_top10_last:,} títulos y {an_hours_last:,.1f} M de horas del contenido anglo.
2. **La brecha con el contenido anglo se achica:** en {first_era} la diferencia en títulos con >= 5 regiones era de
   {an_sp_first - na_sp_first:.1f} p.p. ({an_sp_first}% vs. {na_sp_first}%); en {last_era} es de {an_sp_last - na_sp_last:.1f} p.p.
   ({an_sp_last}% vs. {na_sp_last}%). Con el umbral de >= 10 regiones: {na_10_last}% no anglo vs. {an_10_last}% anglo
   ({'el contenido no anglo ya supera al anglo' if na_10_last > an_10_last else 'el contenido anglo sigue adelante'}).
3. **Cautela:** es una asociación temporal, no un efecto causal. Parte del aumento puede deberse a que IMDb registra
   más títulos alternativos en obras recientes, y el Top 10 de Netflix solo existe desde 2021.
"""

    slots = weekly_slots_by_origin()
    report_md += f"""
### Lugares semanales en los Top 10 por país (apariciones), no títulos distintos
Fuente: `data/netflix_top10_countries.tsv`, {slots['total_slots']:,} lugares (un título en el ranking de un país en una
semana), de **{slots['first_week']}** a **{slots['last_week']}** (fecha de corte: último dato publicado del Top 10
semanal que usamos). 2021 cubre solo desde julio y 2023 solo hasta octubre, así que comparamos porcentajes, no totales.

| Año | Semanas | Lugares | No anglo | Anglo (US/GB) | Sin origen | % no anglo (sobre los que tienen origen) | % no anglo (sobre todos los lugares) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
"""
    for y in slots["by_year"]:
        report_md += (
            f"| {y['year']} | {y['weeks']} | {y['slots']:,} | {y['no_anglo']:,} | {y['anglo']:,} | {y['sin_origen']:,} | "
            f"**{y['pct_no_anglo_con_origen']}%** | {y['pct_no_anglo_sobre_total']}% |\n"
        )
    report_md += """
**Cómo leerlo:** esto mide cuánto del espacio de los rankings por país ocupa el contenido no anglo. Es otra cosa que
los 1.547 vs. 1.121 títulos distintos de la tabla de eras: allí cada título cuenta una vez; acá cuenta una vez por
país y por semana. "Sin origen" son lugares de títulos que no cruzan con el catálogo maestro (menos de 100 votos
en IMDb o nombres que no coinciden); no entran en la primera columna de porcentaje.
"""
    report_file = REPORTS_DIR / "historical_trends_report.md"
    report_file.write_text(report_md, encoding="utf-8")
    
    print(f"  -> Reporte histórico exportado en: {report_file.name}")
    print(trends_df.to_string(index=False))
    return trends_df

def run_stage3():
    return analyze_historical_trends()

if __name__ == "__main__":
    run_stage3()
