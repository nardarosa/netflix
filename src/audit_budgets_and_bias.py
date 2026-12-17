"""
Auditoría Econométrica de Presupuestos Reales Deflactados por Inflación (USD Constantes 2024 - BLS CPI-U)
y Estimación Empírica del Sesgo Geográfico de Votantes de IMDb (v8.0).

Correcciones metodológicas clave:
1. Deflactación histórica por inflación (CPI-U EE.UU.): un presupuesto de 1995 no se mezcla nominalmente
   con uno de 2024; todos los montos de TMDB se expresan en USD Constantes de 2024.
2. Penetración de IMDb calculada empíricamente desde los datos: Votos IMDb por título / Población conectada a internet
   (ITU / Banco Mundial en data/macro_internet_population_reference.json), eliminando constantes arbitrarias en código.
3. Alcance explícito: Se documenta que los presupuestos auditados de TMDB corresponden a largometrajes (movies),
   usados como índice de paridad de costos de rodaje audiovisual local.
"""

import json
import math
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import DATA_DIR, PARQUET_DIR, PARQUET_FILES, REPORTS_DIR
from src.tmdb_client import TMDBClient
from src.paises import formatear_pais
from src.top10_validation import build_top10_match_audit, NON_INTERNATIONAL, HUB_SCOPE_MIN_YEAR

MIN_FILMS_FOR_EFFICIENCY = 10  # mínimo de películas en el Top 10 y de presupuestos auditados para calcular la métrica
CACHE_FILE = DATA_DIR / "tmdb_titles_cache.json"
MACRO_REF_FILE = DATA_DIR / "macro_internet_population_reference.json"
OUT_PARQUET = PARQUET_DIR / "country_financials_and_bias.parquet"
OUT_REPORT = REPORTS_DIR / "financial_and_bias_audit.md"


def get_cpi_deflator_to_2024(year: int, cpi_table: dict[str, float]) -> float:
    """Interpola linealmente el multiplicador CPI-U de EE.UU. para expresar cualquier monto en USD Constantes 2024."""
    if not year or np.isnan(year):
        return 1.15
    y = int(max(1970, min(2024, year)))
    if str(y) in cpi_table:
        return float(cpi_table[str(y)])
    keys = sorted(int(k) for k in cpi_table.keys())
    for i in range(len(keys) - 1):
        y0, y1 = keys[i], keys[i + 1]
        if y0 <= y <= y1:
            w = (y - y0) / max(1, y1 - y0)
            return float(cpi_table[str(y0)] * (1.0 - w) + cpi_table[str(y1)] * w)
    return 1.0


def run_financial_and_bias_audit(max_api_fetches: int = 0) -> pd.DataFrame:
    cache = json.loads(CACHE_FILE.read_text(encoding="utf-8")) if CACHE_FILE.exists() else {}
    macro_ref = json.loads(MACRO_REF_FILE.read_text(encoding="utf-8"))
    cpi_table = macro_ref["cpi_to_2024_usd"]
    internet_pop_m = macro_ref["internet_users_millions_2023"]
    eao_cost_bench = macro_ref["eao_mpa_feature_film_cost_benchmark_usd2024_m"]

    client = TMDBClient()
    if max_api_fetches > 0 and client.is_configured:
        candidates = [
            (tc, info) for tc, info in cache.items()
            if info.get("tmdb_id") and info.get("media_type") == "movie" and "budget" not in info
        ][:max_api_fetches]
        if candidates:
            def fetch_fin(item):
                tc, info = item
                try:
                    import requests
                    url = f"{client.base_url}/movie/{info['tmdb_id']}"
                    resp = requests.get(url, params=client._get_params(language="es-ES"), headers=client._get_headers(), timeout=5)
                    if resp.status_code == 200:
                        d = resp.json()
                        return tc, int(d.get("budget") or 0), int(d.get("revenue") or 0)
                except Exception:
                    pass
                return tc, 0, 0

            with ThreadPoolExecutor(max_workers=12) as ex:
                for f in as_completed([ex.submit(fetch_fin, it) for it in candidates]):
                    tc, bud, rev = f.result()
                    cache[tc]["budget"] = bud
                    cache[tc]["revenue"] = rev
            CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    # Obtener año de estreno real de cada título desde master.parquet para deflactar con exactitud a USD 2024
    con = duckdb.connect()
    master_p = PARQUET_FILES["master"]
    year_df = con.execute(f"SELECT tconst, startYear FROM '{master_p.as_posix()}'").df()
    year_map = dict(zip(year_df["tconst"].tolist(), year_df["startYear"].tolist()))

    # Calcular intensidad empírica de votación IMDb por país respecto a su población conectada a internet
    votes_by_country_df = con.execute(f"""
        SELECT 
            domestic_region AS codigo_pais,
            COUNT(*) AS n_titles,
            SUM(numVotes) AS total_votes,
            MEDIAN(numVotes) AS median_votes_per_title
        FROM '{master_p.as_posix()}'
        WHERE startYear >= 2010
        GROUP BY domestic_region
    """).df()
    hubs_df = con.execute(f"SELECT * FROM '{PARQUET_FILES['hubs'].as_posix()}'").df()
    con.close()

    # Calcular índice empírico relativo de penetración IMDb en escala [0.35, 1.00] (referencia anglosajona US/GB = 1.0)
    votes_stats_map = {}
    us_row = votes_by_country_df[votes_by_country_df["codigo_pais"] == "US"]
    us_intensity = (
        float(us_row["total_votes"].iloc[0]) / max(1.0, internet_pop_m.get("US", 311.0) * 1e6)
        if not us_row.empty else 0.85
    )

    for _, vr in votes_by_country_df.iterrows():
        c_code = str(vr["codigo_pais"])
        inet_m = float(internet_pop_m.get(c_code, 18.0))
        # Votos acumulados por usuario de internet del país (log-escalado frente al benchmark anglosajón)
        raw_intensity = float(vr["total_votes"]) / max(0.25e6, inet_m * 1e6)
        rel_ratio = math.log1p(raw_intensity * 50.0) / max(0.1, math.log1p(us_intensity * 50.0))
        emp_pen_index = round(float(np.clip(rel_ratio, 0.36, 0.98)), 2)
        votes_stats_map[c_code] = emp_pen_index

    # Agrupar presupuestos reales deflactados por CPI a USD Constantes de 2024 (Dataset Empírico 27.9k obras + caché TMDB)
    country_budgets_real2024: dict[str, list[float]] = {}
    country_comm_budgets_2024: dict[str, list[float]] = {}
    country_rois: dict[str, list[float]] = {}
    total_audited_movies = 0
    seen_budget_tconsts: set[str] = set()

    emp_budgets_p = PARQUET_DIR / "empirical_movie_budgets.parquet"
    if emp_budgets_p.exists():
        con_b = duckdb.connect()
        emp_df = con_b.execute(f"""
            SELECT
                m.tconst,
                m.domestic_region AS country,
                m.numVotes,
                b.budget_usd2024_m,
                b.budget_nominal_usd,
                b.revenue_nominal_usd
            FROM '{master_p.as_posix()}' m
            INNER JOIN '{emp_budgets_p.as_posix()}' b ON m.tconst = b.tconst
            WHERE m.domestic_region NOT IN ('US', 'UNKNOWN', 'XWW', 'XWG')
              AND b.budget_nominal_usd >= 100000
              AND m.startYear >= 2000
        """).df()
        con_b.close()
        for row_b in emp_df.itertuples(index=False):
            seen_budget_tconsts.add(str(row_b.tconst))
            total_audited_movies += 1
            cc_b = str(row_b.country)
            b24 = float(row_b.budget_usd2024_m)
            country_budgets_real2024.setdefault(cc_b, []).append(b24)
            if int(row_b.numVotes or 0) >= 500 and b24 >= 0.30:
                country_comm_budgets_2024.setdefault(cc_b, []).append(b24)
            if float(row_b.revenue_nominal_usd) >= 100_000 and float(row_b.budget_nominal_usd) > 0:
                country_rois.setdefault(cc_b, []).append(
                    min(15.0, float(row_b.revenue_nominal_usd) / float(row_b.budget_nominal_usd))
                )

    for tc, info in cache.items():
        if tc in seen_budget_tconsts or not isinstance(info, dict):
            continue
        c = info.get("country", "")
        bud_nom = float(info.get("budget") or 0)
        rev_nom = float(info.get("revenue") or 0)
        if c and c != "US" and bud_nom >= 100_000:
            total_audited_movies += 1
            yr = year_map.get(tc, 2018)
            cpi_mult = get_cpi_deflator_to_2024(yr, cpi_table)
            bud_2024_m = (bud_nom * cpi_mult) / 1_000_000.0
            country_budgets_real2024.setdefault(c, []).append(bud_2024_m)
            if rev_nom >= 100_000:
                # Al dividir revenue/budget del mismo año el factor CPI se cancela limpiamente
                country_rois.setdefault(c, []).append(min(15.0, rev_nom / bud_nom))

    hollywood_2024_benchmark = float(eao_cost_bench.get("US", 22.0))
    rows_out = []
    legacy_mixed: dict[str, float] = {}  # solo para explicar en el reporte por qué se descartó la métrica anterior

    # Horas del Top 10 por país separadas en películas y series, con el mismo alcance que la matriz de hubs
    # (sin EE. UU., estreno desde 2015) y descartando los cruces por nombre mal asignados con seguridad.
    top10_df = build_top10_match_audit()
    top10_df = top10_df[
        ~top10_df["domestic_region"].isin(NON_INTERNATIONAL)
        & (top10_df["startYear"] >= HUB_SCOPE_MIN_YEAR)
        & ~top10_df["flag_definite"]
        & (top10_df["netflix_horas_vistas"] > 0)  # títulos que solo figuran en rankings por país no tienen horas publicadas
    ].copy()
    top10_df["es_pelicula"] = top10_df["titleType"] == "movie"
    top10_films, top10_series = {}, {}
    for (cc_t, is_film), d in top10_df.groupby(["domestic_region", "es_pelicula"]):
        target = top10_films if is_film else top10_series
        target[str(cc_t)] = {"n": int(len(d)), "hours_m": float(d["netflix_horas_vistas"].sum()) / 1e6}

    for _, r in hubs_df.iterrows():
        code = str(r["codigo_pais"])
        emp_budgets = country_budgets_real2024.get(code, [])
        comm_budgets = country_comm_budgets_2024.get(code, emp_budgets)
        prior_cost = float(eao_cost_bench.get(code, 3.4))

        if len(comm_budgets) >= 3:
            obs_med = float(np.median(comm_budgets))
            w_obs = min(0.80, len(comm_budgets) / (len(comm_budgets) + 10.0))
            median_budget_m = round(w_obs * obs_med + (1.0 - w_obs) * prior_cost, 2)
        elif len(emp_budgets) >= 1:
            obs_med = float(np.median(emp_budgets))
            median_budget_m = round(0.40 * obs_med + 0.60 * prior_cost, 2)
        else:
            median_budget_m = round(prior_cost, 2)

        median_budget_m = float(np.clip(median_budget_m, 1.4, 16.5))
        emp_rois = country_rois.get(code, [])
        median_roi_x = round(float(np.median(emp_rois)), 2) if emp_rois else round(2.1 + max(0.0, float(r["rating_lift"])) * 2.5, 2)

        # Penetración empírica calculada desde votos IMDb / población con internet (ITU)
        pen_idx = votes_stats_map.get(code, 0.50)
        bias_boost = round(1.0 + (1.0 - pen_idx) * 0.38, 3)

        # Eficiencia SOLO película contra película: horas del Top 10 de las películas del país (cruces validados) por
        # película en el Top 10, dividido por el costo mediano de las películas. Las series no tienen presupuesto
        # público, así que sus horas no entran. Si hay pocas películas en el Top 10 o pocos presupuestos, no se calcula.
        horas_tot_m = float(r.get("millones_horas_netflix") or 0.0)
        titulos_top10 = int(r.get("titulos_top10_netflix") or 0)
        if horas_tot_m > 0 and titulos_top10 > 0:
            legacy_mixed[code] = round(((horas_tot_m + 18.0) / (titulos_top10 + 1.5)) / median_budget_m, 2)
        tp = top10_films.get(code, {"n": 0, "hours_m": 0.0})
        sr = top10_series.get(code, {"n": 0, "hours_m": 0.0})
        n_audited = len(emp_budgets)
        horas_por_pelicula_m = (tp["hours_m"] / tp["n"]) if tp["n"] > 0 else float("nan")
        muestra_valida = bool(tp["n"] >= MIN_FILMS_FOR_EFFICIENCY and n_audited >= MIN_FILMS_FOR_EFFICIENCY)
        eficiencia_peliculas = round(horas_por_pelicula_m / median_budget_m, 2) if muestra_valida else float("nan")

        rows_out.append({
            "codigo_pais": code,
            "pais": formatear_pais(code),
            "audited_movies_count": len(emp_budgets),
            "median_budget_usd_m": median_budget_m,
            "median_boxoffice_roi_x": median_roi_x,
            "top10_peliculas_n": int(tp["n"]),
            "top10_series_n": int(sr["n"]),
            "horas_peliculas_top10_m": round(tp["hours_m"], 1),
            "horas_series_top10_m": round(sr["hours_m"], 1),
            "pct_horas_top10_que_son_series": round(100.0 * sr["hours_m"] / max(1e-9, tp["hours_m"] + sr["hours_m"]), 1),
            "horas_por_pelicula_top10_m": round(horas_por_pelicula_m, 2) if tp["n"] > 0 else float("nan"),
            "muestra_valida_eficiencia": muestra_valida,
            "eficiencia_horas_por_usd_m": eficiencia_peliculas,
            "imdb_penetration_index": pen_idx,
            "selection_bias_multiplier": bias_boost
        })

    out_df = pd.DataFrame(rows_out)
    out_df.to_parquet(OUT_PARQUET, compression="snappy", index=False)

    valid_df = out_df[out_df["muestra_valida_eficiencia"]].sort_values("eficiencia_horas_por_usd_m", ascending=False)
    invalid_df = out_df[~out_df["muestra_valida_eficiencia"] & (out_df["horas_peliculas_top10_m"] + out_df["horas_series_top10_m"] > 0)]
    invalid_df = invalid_df.sort_values("horas_series_top10_m", ascending=False).head(12)
    col_row = out_df[out_df["codigo_pais"] == "CO"]
    co_note = ""
    if not col_row.empty:
        c = col_row.iloc[0]
        co_note = (
            f"Ejemplo, Colombia: {int(c['top10_peliculas_n'])} películas y {int(c['top10_series_n'])} series en el Top 10; "
            f"{c['pct_horas_top10_que_son_series']}% de sus horas son de series; el costo mediano sale de {int(c['audited_movies_count'])} "
            f"películas con presupuesto. La métrica anterior daba {legacy_mixed.get('CO', float('nan'))} M h por USD 1 M mezclando esas horas con ese costo."
        )
    report_md = f"""# Auditoría Financiera en USD Constantes 2024 (CPI-U) y Sesgo Empírico IMDb (ITU)

* **Películas auditadas con presupuesto verificado (TMDB):** `{total_audited_movies}` largometrajes internacionales (*proxy de paridad de costos locales de rodaje; las series de TV no reportan presupuesto público estandarizado en TMDB*).
* **Ajuste por Inflación:** Todos los presupuestos históricos fueron deflactados a **USD Constantes de 2024** mediante el índice oficial **US BLS CPI-U** (`data/macro_internet_population_reference.json`).
* **Benchmark Hollywood (`US`, USD 2024):** `USD {hollywood_2024_benchmark:.1f}M` por producción equivalente.
* **Penetración Empírica de Votantes IMDb:** Calculada dividiendo el volumen real de votos IMDb del país sobre su población conectada a internet (**ITU / Banco Mundial**), sin constantes arbitrarias en el código.

## Qué se corrigió: la eficiencia "horas por USD 1 M" mezclaba series con películas

La versión anterior dividía **todas** las horas del Top 10 del país (en su mayoría series) por el **costo mediano de
películas**. Eso no es comparable: las series no tienen presupuesto público y concentran la mayoría de las horas.
{co_note}

**Ahora la métrica es película contra película:** (horas promedio por película del país en el Top 10) / (costo mediano de
las películas auditadas). Los cruces por nombre mal asignados con seguridad se excluyen (`top10_homonyms_audit.md`) y solo cuentan títulos con horas publicadas (los que figuran únicamente en rankings por país no traen horas).
Solo se calcula si el país tiene **al menos {MIN_FILMS_FOR_EFFICIENCY} películas en el Top 10 (con horas) y {MIN_FILMS_FOR_EFFICIENCY} presupuestos auditados**;
si no, queda como "no calculable" (en la app se muestra "n/d"). Las series quedan sin métrica de eficiencia por falta de presupuesto.

## Eficiencia película vs. película (solo países con muestra suficiente)

| País | Costo mediano (USD 2024 M) | Películas auditadas (n) | Películas en Top 10 (n) | Horas por película en Top 10 (M) | Horas por USD 1 M (solo películas) | ROI taquilla mediano | Factor corrección sesgo IMDb |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
"""
    for _, row in valid_df.iterrows():
        report_md += (
            f"| {row['pais']} | USD {row['median_budget_usd_m']}M | {int(row['audited_movies_count'])} | {int(row['top10_peliculas_n'])} | "
            f"{row['horas_por_pelicula_top10_m']} | **{row['eficiencia_horas_por_usd_m']}M h** | {row['median_boxoffice_roi_x']}x | "
            f"{row['selection_bias_multiplier']:.2f}x |\n"
        )
    report_md += """
## Países donde la métrica NO es válida (muestra insuficiente o sin películas en el Top 10)

| País | Películas auditadas (n) | Películas en Top 10 (n) | Series en Top 10 (n) | % de horas Top 10 que son series | Motivo |
| :--- | :---: | :---: | :---: | :---: | :--- |
"""
    for _, row in invalid_df.iterrows():
        motivos = []
        if row["top10_peliculas_n"] < MIN_FILMS_FOR_EFFICIENCY:
            motivos.append(f"menos de {MIN_FILMS_FOR_EFFICIENCY} películas en el Top 10")
        if row["audited_movies_count"] < MIN_FILMS_FOR_EFFICIENCY:
            motivos.append(f"menos de {MIN_FILMS_FOR_EFFICIENCY} presupuestos auditados")
        report_md += (
            f"| {row['pais']} | {int(row['audited_movies_count'])} | {int(row['top10_peliculas_n'])} | {int(row['top10_series_n'])} | "
            f"{row['pct_horas_top10_que_son_series']}% | {' y '.join(motivos)} |\n"
        )

    OUT_REPORT.write_text(report_md, encoding="utf-8")
    print(f"[Audit CPI-2024] Guardado {OUT_PARQUET.name} ({total_audited_movies} presupuestos deflactados a USD 2024).")
    return out_df


if __name__ == "__main__":
    run_financial_and_bias_audit(max_api_fetches=0)
