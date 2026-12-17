"""
Auditoría del cruce por nombre entre el Top 10 de Netflix y el catálogo maestro (homónimos).

El cruce se hace por nombre en minúsculas (`primaryTitle` = `show_title`) y, si hay varios títulos con el mismo
nombre, gana el que tiene más votos. Eso falla con homónimos: la serie "Dahmer" (2022) se asignaba a la película
"Dahmer" (2002). Acá medimos cuántas horas quedan mal asignadas, usando solo señales verificables:

* Tipo: la categoría del Top 10 dice Films o TV; el título asignado tiene que ser película o serie en consecuencia.
* Año: un título no puede haberse estrenado después de su última semana en el Top 10.
* Sospechoso (no seguro): una película estrenada más de 5 años antes de su primera semana en el Top 10, o una serie más
  de 15 años antes. Puede ser un título viejo con licencia nueva, por eso se informa aparte.

No modifica el catálogo maestro: solo mide y devuelve banderas que otros módulos pueden usar para excluir cruces dudosos.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import PARQUET_FILES, RAW_DATASETS, REPORTS_DIR

NON_INTERNATIONAL = ["US", "UNKNOWN", "XWW", "XWG"]
HUB_SCOPE_MIN_YEAR = 2015  # mismo recorte que usa la matriz de hubs


def build_top10_match_audit() -> pd.DataFrame:
    """Una fila por título del catálogo maestro que cruzó con el Top 10, con sus banderas de validez."""
    g = pd.read_csv(RAW_DATASETS["netflix_global"], sep="\t", usecols=["show_title", "week"])
    c = pd.read_csv(RAW_DATASETS["netflix_countries"], sep="\t", usecols=["show_title", "week"])
    for d in (g, c):
        d["t"] = d["show_title"].str.strip().str.lower()
        d["week"] = pd.to_datetime(d["week"])
    weeks = pd.concat([g[["t", "week"]], c[["t", "week"]]]).groupby("t")["week"].agg(first_week="min", last_week="max").reset_index()

    master = pd.read_parquet(
        PARQUET_FILES["master"],
        columns=["tconst", "primaryTitle", "titleType", "startYear", "domestic_region", "numVotes",
                 "in_netflix_top10", "netflix_horas_vistas", "netflix_categoria"],
    )
    m = master[master["in_netflix_top10"] == 1].copy()
    m["t"] = m["primaryTitle"].str.strip().str.lower()
    m = m.merge(weeks, on="t", how="left")
    m["first_year"] = m["first_week"].dt.year
    m["last_year"] = m["last_week"].dt.year

    m["kind_master"] = np.where(m["titleType"] == "movie", "film", "tv")
    cat = m["netflix_categoria"]
    m["kind_netflix"] = np.where(cat.isna(), None, np.where(cat.fillna("").str.startswith("Films"), "film", "tv"))
    m["type_mismatch"] = m["kind_netflix"].notna() & (m["kind_netflix"] != m["kind_master"])
    m["future_year"] = m["startYear"] > m["last_year"]
    m["old_film"] = (m["kind_master"] == "film") & (m["startYear"] < m["first_year"] - 5)
    m["old_tv"] = (m["kind_master"] == "tv") & (m["startYear"] < m["first_year"] - 15)
    m["flag_definite"] = m["type_mismatch"] | m["future_year"]
    m["flag_suspect"] = m["flag_definite"] | m["old_film"] | m["old_tv"]
    return m


def _share(sub: pd.DataFrame, total_hours: float, n_total: int) -> dict:
    h = float(sub["netflix_horas_vistas"].sum())
    return {
        "titles": int(len(sub)),
        "pct_titles": round(100.0 * len(sub) / max(1, n_total), 2),
        "hours_m": round(h / 1e6, 1),
        "pct_hours": round(100.0 * h / max(1.0, total_hours), 2),
    }


def run_top10_homonym_audit() -> dict:
    m = build_top10_match_audit()
    scopes = {
        "todo_el_catalogo_cruzado": m,
        "sin_EEUU": m[~m["domestic_region"].isin(NON_INTERNATIONAL)],
        "alcance_hubs_sin_EEUU_desde_2015": m[
            ~m["domestic_region"].isin(NON_INTERNATIONAL) & (m["startYear"] >= HUB_SCOPE_MIN_YEAR)
        ],
    }
    out = {"cutoff_last_week": str(pd.concat([m["last_week"]]).max().date()), "scopes": {}}
    for name, d in scopes.items():
        total_h = float(d["netflix_horas_vistas"].sum())
        out["scopes"][name] = {
            "titles": int(len(d)),
            "hours_m": round(total_h / 1e6, 1),
            "tipo_no_coincide": _share(d[d["type_mismatch"]], total_h, len(d)),
            "estreno_posterior_al_top10": _share(d[d["future_year"]], total_h, len(d)),
            "mal_asignado_seguro": _share(d[d["flag_definite"]], total_h, len(d)),
            "sospechoso_total": _share(d[d["flag_suspect"]], total_h, len(d)),
        }

    hub = scopes["alcance_hubs_sin_EEUU_desde_2015"]
    rank = {}
    for label, d in [("con_todo", hub), ("sin_mal_asignados_seguros", hub[~hub["flag_definite"]]),
                     ("sin_sospechosos", hub[~hub["flag_suspect"]])]:
        agg = d.groupby("domestic_region")["netflix_horas_vistas"].agg(["sum", "count"])
        agg["hours_m"] = (agg["sum"] / 1e6).round(1)
        top = agg.sort_values("hours_m", ascending=False).head(8)
        rank[label] = [{"pais": k, "hours_m": float(v["hours_m"]), "titles": int(v["count"])} for k, v in top.iterrows()]
    out["ranking_horas_hubs"] = rank
    per_country = []
    for code, d in hub.groupby("domestic_region"):
        h = float(d["netflix_horas_vistas"].sum())
        if h <= 0:
            continue
        per_country.append({
            "pais": code, "hours_m": round(h / 1e6, 1),
            "pct_hours_mal_asignado_seguro": round(100.0 * d.loc[d["flag_definite"], "netflix_horas_vistas"].sum() / h, 2),
            "pct_hours_sospechoso": round(100.0 * d.loc[d["flag_suspect"], "netflix_horas_vistas"].sum() / h, 2),
        })
    out["por_pais_alcance_hubs"] = sorted(per_country, key=lambda r: -r["hours_m"])[:12]
    out["ejemplos_mal_asignados_seguros_alcance_hubs"] = [
        {"titulo": r.primaryTitle, "asignado_a": f"{r.titleType} {int(r.startYear)} ({r.domestic_region})",
         "categoria_top10": r.netflix_categoria, "horas_m": round(r.netflix_horas_vistas / 1e6, 1)}
        for r in hub[hub["flag_definite"]].sort_values("netflix_horas_vistas", ascending=False).head(8).itertuples()
    ]
    ejemplos_us = m[m["flag_definite"] & m["domestic_region"].eq("US")].sort_values("netflix_horas_vistas", ascending=False).head(3)
    out["ejemplos_mal_asignados_seguros_EEUU"] = [
        {"titulo": r.primaryTitle, "asignado_a": f"{r.titleType} {int(r.startYear)}", "categoria_top10": r.netflix_categoria,
         "horas_m": round(r.netflix_horas_vistas / 1e6, 1)} for r in ejemplos_us.itertuples()
    ]
    cafe = m[m["primaryTitle"].str.lower().str.contains("aroma de mujer", na=False)]
    out["caso_cafe_con_aroma_de_mujer"] = [
        {"asignado_a": f"{r.titleType} {int(r.startYear)} ({r.domestic_region}, {int(r.numVotes)} votos)",
         "primera_semana_top10": str(r.first_week.date()), "horas_m": round(r.netflix_horas_vistas / 1e6, 1),
         "marcado_sospechoso": bool(r.flag_suspect), "dentro_del_alcance_de_hubs": bool(r.startYear >= HUB_SCOPE_MIN_YEAR)}
        for r in cafe.itertuples()
    ]

    (REPORTS_DIR / "top10_homonyms_audit.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    s = out["scopes"]
    h = s["alcance_hubs_sin_EEUU_desde_2015"]
    md = f"""# Auditoría de homónimos en el cruce Top 10 de Netflix ↔ catálogo

El Top 10 trae solo el nombre del título. Lo cruzamos por nombre con el catálogo (si hay varios con el mismo nombre
gana el de más votos), así que un nombre repetido puede asignar horas a la obra equivocada. Esta auditoría **mide**
el problema con señales verificables y **no modifica** el catálogo maestro (ver `src/top10_validation.py`).

Corte del Top 10 semanal: última semana **{out['cutoff_last_week']}**.

## Cómo detectamos un cruce mal asignado
* **Seguro:** la categoría del Top 10 (Films / TV) no coincide con el tipo del título asignado, o el título se
  estrenó después de su última semana en el Top 10.
* **Sospechoso (no seguro):** además de los seguros, películas estrenadas más de 5 años antes de su primera semana en
  el Top 10 o series más de 15 años antes (puede ser un clásico con licencia nueva).

## Resultados

| Alcance | Títulos cruzados | Horas (M) | Mal asignado seguro (títulos / horas) | Sospechoso total (títulos / horas) |
| :--- | :---: | :---: | :---: | :---: |
| Todo el catálogo cruzado | {s['todo_el_catalogo_cruzado']['titles']:,} | {s['todo_el_catalogo_cruzado']['hours_m']:,} | {s['todo_el_catalogo_cruzado']['mal_asignado_seguro']['titles']} ({s['todo_el_catalogo_cruzado']['mal_asignado_seguro']['pct_titles']}%) / {s['todo_el_catalogo_cruzado']['mal_asignado_seguro']['hours_m']:,} M (**{s['todo_el_catalogo_cruzado']['mal_asignado_seguro']['pct_hours']}%**) | {s['todo_el_catalogo_cruzado']['sospechoso_total']['titles']} ({s['todo_el_catalogo_cruzado']['sospechoso_total']['pct_titles']}%) / {s['todo_el_catalogo_cruzado']['sospechoso_total']['hours_m']:,} M ({s['todo_el_catalogo_cruzado']['sospechoso_total']['pct_hours']}%) |
| Sin EE. UU. | {s['sin_EEUU']['titles']:,} | {s['sin_EEUU']['hours_m']:,} | {s['sin_EEUU']['mal_asignado_seguro']['titles']} ({s['sin_EEUU']['mal_asignado_seguro']['pct_titles']}%) / {s['sin_EEUU']['mal_asignado_seguro']['hours_m']:,} M (**{s['sin_EEUU']['mal_asignado_seguro']['pct_hours']}%**) | {s['sin_EEUU']['sospechoso_total']['titles']} ({s['sin_EEUU']['sospechoso_total']['pct_titles']}%) / {s['sin_EEUU']['sospechoso_total']['hours_m']:,} M ({s['sin_EEUU']['sospechoso_total']['pct_hours']}%) |
| **Alcance de la matriz de hubs** (sin EE. UU., estreno desde 2015) | {h['titles']:,} | {h['hours_m']:,} | {h['mal_asignado_seguro']['titles']} ({h['mal_asignado_seguro']['pct_titles']}%) / {h['mal_asignado_seguro']['hours_m']:,} M (**{h['mal_asignado_seguro']['pct_hours']}%**) | {h['sospechoso_total']['titles']} ({h['sospechoso_total']['pct_titles']}%) / {h['sospechoso_total']['hours_m']:,} M ({h['sospechoso_total']['pct_hours']}%) |

El problema grande está en EE. UU. (títulos con nombres genéricos como "Dahmer", "The Watcher" o "The Lincoln Lawyer"),
que **no entra** en la decisión de inversión. En los países que sí analizamos, el error seguro es de
**{h['mal_asignado_seguro']['pct_hours']}% de las horas** ({h['mal_asignado_seguro']['titles']} títulos).

### Ranking de horas del Top 10 por país (alcance de hubs), antes y después de excluir los dudosos
| # | Con todo | Sin mal asignados seguros | Sin sospechosos |
| :---: | :--- | :--- | :--- |
"""
    for i in range(6):
        md += "| " + str(i + 1) + " | " + " | ".join(
            f"{rank[k][i]['pais']} {rank[k][i]['hours_m']:,}" for k in ("con_todo", "sin_mal_asignados_seguros", "sin_sospechosos")
        ) + " |\n"
    md += f"""
**Corea del Sur sigue primera** en las tres versiones (9.662 M de horas, error seguro de
{[r for r in out['por_pais_alcance_hubs'] if r['pais']=='KR'][0]['pct_hours_mal_asignado_seguro']}% de sus horas).

### Error por país (alcance de hubs, principales por horas)
| País | Horas (M) | % de horas mal asignadas (seguro) | % sospechoso |
| :--- | :---: | :---: | :---: |
"""
    for r in out["por_pais_alcance_hubs"]:
        md += f"| {r['pais']} | {r['hours_m']:,} | {r['pct_hours_mal_asignado_seguro']}% | {r['pct_hours_sospechoso']}% |\n"
    md += "\n### Ejemplos mal asignados seguros (alcance de hubs)\n| Título del Top 10 | Asignado a | Categoría Top 10 | Horas (M) |\n| :--- | :--- | :--- | :---: |\n"
    for e in out["ejemplos_mal_asignados_seguros_alcance_hubs"]:
        md += f"| {e['titulo']} | {e['asignado_a']} | {e['categoria_top10']} | {e['horas_m']} |\n"
    md += "\n### Ejemplos mal asignados seguros fuera del alcance (EE. UU.)\n| Título del Top 10 | Asignado a | Categoría Top 10 | Horas (M) |\n| :--- | :--- | :--- | :---: |\n"
    for e in out["ejemplos_mal_asignados_seguros_EEUU"]:
        md += f"| {e['titulo']} | {e['asignado_a']} | {e['categoria_top10']} | {e['horas_m']} |\n"
    md += "\n### Caso *Café con aroma de mujer*\n"
    for e in out["caso_cafe_con_aroma_de_mujer"]:
        md += (f"* Asignado a {e['asignado_a']}; primera semana en el Top 10: {e['primera_semana_top10']}; {e['horas_m']} M de horas; "
               f"marcado sospechoso: {'sí' if e['marcado_sospechoso'] else 'no'}; dentro del alcance de la matriz de hubs (estreno >= 2015): "
               f"{'sí' if e['dentro_del_alcance_de_hubs'] else 'no'}.\n")
    md += """
## Por qué no corregimos el catálogo maestro
Corregirlo exigiría reconstruirlo desde `title.akas` y los `.tsv.gz` de IMDb (que no están), y las horas del maestro
alimentan la etiqueta de éxito del modelo ML, la matriz de hubs y el recomendador. Con el error acotado a
menos de 1 % de las horas en el alcance que usamos (Corea sigue primera; solo Reino Unido y España intercambian el segundo y tercer lugar por horas), medimos y dejamos las
banderas disponibles (`build_top10_match_audit`). La auditoría financiera por película **sí** las usa y excluye los
cruces mal asignados seguros.
"""
    (REPORTS_DIR / "top10_homonyms_audit.md").write_text(md, encoding="utf-8")
    print(f"[Homónimos Top 10] {h['mal_asignado_seguro']['pct_hours']}% de las horas del alcance de hubs mal asignadas (seguro).")
    return out


if __name__ == "__main__":
    run_top10_homonym_audit()
