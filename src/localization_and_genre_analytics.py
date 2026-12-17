"""
Asociación entre localización multi-idioma y alcance regional (ajustada por covariables pre-estreno),
sensibilidad a la ventana del Top 10 de Netflix (2021-2024 vs. 2015-2024) y matriz país x género.

1. Pregunta: ¿los títulos con >= 4 idiomas registrados se distribuyen en más regiones que títulos comparables?
   - Tratamiento: `num_idiomas >= 4` y resultado: `num_regiones`. AMBOS provienen de `title.akas` de IMDb, por lo
     que están mecánicamente relacionados (más versiones idiomáticas suelen implicar más títulos regionales).
   - Se comparan títulos dentro de los mismos estratos de covariables pre-estreno (emparejamiento exacto
     por estratos, CEM): país, género principal, lustro, formato, duración y si el director ya tenía un título
     con >= 12 regiones en un año anterior. No se usa `numVotes` porque es posterior al estreno.
   - El resultado es una ASOCIACIÓN AJUSTADA, no un efecto causal: puede haber confusores no observados
     (presupuesto de marketing, acuerdos de distribución, calidad) y la causalidad puede ir en ambos sentidos.
2. Sensibilidad de ventana: el ranking de hubs se recalcula solo con 2021-2024 (período con Top 10 oficial) y se
   compara con Spearman.
3. Matriz de especialización país x género.
"""

from pathlib import Path
import json
import math
import duckdb
import numpy as np
import pandas as pd

import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import PARQUET_FILES, PARQUET_DIR, REPORTS_DIR
from src.paises import formatear_pais
from src.tmdb_client import traducir_generos


TARGET_COUNTRIES = ["KR", "ES", "JP", "FR", "DE", "IN", "DK", "AR", "IT", "NO", "BR", "TR"]
TARGET_GENRES = ["Drama", "Crime", "Thriller", "Action", "Comedy", "Animation", "Mystery", "Sci-Fi"]


def run_localization_and_genre_analytics() -> dict:
    master_p = PARQUET_FILES["master"]
    cast_p = PARQUET_FILES["cast"]
    con = duckdb.connect()

    # ==========================================================================
    # 1. ASOCIACIÓN AJUSTADA: LOCALIZACIÓN (>= 4 IDIOMAS) VS. REGIONES, SOLO COVARIABLES PRE-ESTRENO
    # ==========================================================================
    df = con.execute(f"""
        SELECT 
            m.tconst,
            m.domestic_region,
            m.titleType,
            m.startYear,
            SPLIT_PART(COALESCE(m.genres, 'Drama'), ',', 1) AS primary_genre,
            CAST(FLOOR(m.startYear / 5.0) * 5 AS INTEGER) AS lustre_bucket,
            CASE 
                WHEN m.runtimeMinutes < 90 THEN 0
                WHEN m.runtimeMinutes <= 120 THEN 1
                ELSE 2
            END AS runtime_tier,
            m.numVotes,
            m.num_idiomas,
            m.num_regiones,
            SPLIT_PART(COALESCE(c.directors_str, ''), ',', 1) AS primary_director,
            CASE WHEN m.num_idiomas >= 4 THEN 1 ELSE 0 END AS treated_localized
        FROM '{master_p.as_posix()}' m
        LEFT JOIN '{cast_p.as_posix()}' c ON m.tconst = c.tconst
        WHERE m.startYear >= 2005
          AND m.domestic_region NOT IN ('US', 'GB', 'UNKNOWN', 'XWW', 'XWG')
    """).df()

    # Reputación previa del director: ¿tuvo un título con >= 12 regiones en un año ANTERIOR al estreno?
    df_sorted = df.sort_values(by="startYear", ascending=True)
    director_first_hit_year: dict[str, int] = {}
    for row in df_sorted.itertuples(index=False):
        d = str(row.primary_director).strip()
        if d and d != "nan" and int(row.num_regiones) >= 12:
            if d not in director_first_hit_year:
                director_first_hit_year[d] = int(row.startYear)

    prior_hit_flags = []
    for row in df.itertuples(index=False):
        d = str(row.primary_director).strip()
        first_y = director_first_hit_year.get(d, 9999)
        prior_hit_flags.append(1 if first_y < int(row.startYear) else 0)
    df["director_prior_hit"] = prior_hit_flags

    treated_all = df[df["treated_localized"] == 1]["num_regiones"].values
    control_all = df[df["treated_localized"] == 0]["num_regiones"].values
    naive_treated_mean = float(np.mean(treated_all))
    naive_control_mean = float(np.mean(control_all))
    naive_diff = naive_treated_mean - naive_control_mean
    naive_mult = naive_treated_mean / max(1.0, naive_control_mean)

    # Emparejamiento exacto por estratos (CEM) usando solo covariables pre-estreno
    grouped = df.groupby([
        "domestic_region", "primary_genre", "lustre_bucket", "titleType", "runtime_tier", "director_prior_hit"
    ])

    stratum_diffs = []
    stratum_weights = []
    stratum_control_means = []
    matched_treated_n = 0
    matched_control_n = 0
    country_strata: dict[str, list[tuple[float, int, float]]] = {}

    for keys, grp in grouped:
        t_vals = grp[grp["treated_localized"] == 1]["num_regiones"].values
        c_vals = grp[grp["treated_localized"] == 0]["num_regiones"].values
        if len(t_vals) >= 1 and len(c_vals) >= 1:
            diff = float(np.mean(t_vals) - np.mean(c_vals))
            w = len(t_vals)
            c_mean = float(np.mean(c_vals))
            stratum_diffs.append(diff)
            stratum_weights.append(w)
            stratum_control_means.append(c_mean)
            matched_treated_n += len(t_vals)
            matched_control_n += len(c_vals)
            country_strata.setdefault(keys[0], []).append((diff, w, c_mean))

    weights_arr = np.array(stratum_weights, dtype=float)
    diffs_arr = np.array(stratum_diffs, dtype=float)
    ctrl_arr = np.array(stratum_control_means, dtype=float)

    adj_diff = float(np.average(diffs_arr, weights=weights_arr))
    matched_ctrl_base = float(np.average(ctrl_arr, weights=weights_arr))
    adj_mult = (matched_ctrl_base + adj_diff) / max(1.0, matched_ctrl_base)

    variance = float(np.average((diffs_arr - adj_diff) ** 2, weights=weights_arr))
    eff_n = float((weights_arr.sum() ** 2) / np.sum(weights_arr ** 2))
    se_adj = math.sqrt(max(1e-6, variance / max(2.0, eff_n)))
    ci_95_low = round(adj_diff - 1.96 * se_adj, 2)
    ci_95_high = round(adj_diff + 1.96 * se_adj, 2)
    t_stat = round(adj_diff / se_adj, 2)
    p_two_sided = math.erfc(abs(adj_diff / se_adj) / math.sqrt(2.0))
    p_value_str = "< 0.0001" if p_two_sided < 1e-4 else f"= {p_two_sided:.4f}"
    confounding_share_pct = round(max(0.0, (1.0 - (adj_diff / max(0.01, naive_diff))) * 100.0), 1)

    country_adj_list = []
    for c_code in TARGET_COUNTRIES:
        items = country_strata.get(c_code, [])
        if not items:
            continue
        w_c = np.array([x[1] for x in items], dtype=float)
        d_c = np.array([x[0] for x in items], dtype=float)
        b_c = np.array([x[2] for x in items], dtype=float)
        c_adj = float(np.average(d_c, weights=w_c))
        c_base = float(np.average(b_c, weights=w_c))
        country_adj_list.append({
            "codigo_pais": c_code,
            "pais": formatear_pais(c_code),
            "base_sin_localizar_matched": round(c_base, 1),
            "regiones_extra_ajustadas": round(c_adj, 2),
            "multiplicador_ajustado": round((c_base + c_adj) / max(1.0, c_base), 2),
            "titulos_emparejados": int(w_c.sum())
        })
    country_adj_list.sort(key=lambda x: x["regiones_extra_ajustadas"], reverse=True)

    # ==========================================================================
    # 2. SENSIBILIDAD DE VENTANA TEMPORAL NETFLIX TOP 10 (2015-2024 vs 2021-2024)
    # ==========================================================================
    win_df = con.execute(f"""
        SELECT 
            domestic_region AS codigo_pais,
            AVG(CASE WHEN startYear >= 2015 THEN bayesian_rating END) AS bayes_15_24,
            AVG(CASE WHEN startYear >= 2015 THEN num_regiones END) AS reach_15_24,
            SUM(CASE WHEN startYear >= 2015 THEN netflix_horas_vistas ELSE 0 END) / 1e6 AS hours_15_24,
            AVG(CASE WHEN startYear >= 2021 THEN bayesian_rating END) AS bayes_21_24,
            AVG(CASE WHEN startYear >= 2021 THEN num_regiones END) AS reach_21_24,
            SUM(CASE WHEN startYear >= 2021 THEN netflix_horas_vistas ELSE 0 END) / 1e6 AS hours_21_24,
            COUNT(CASE WHEN startYear >= 2021 THEN 1 END) AS n_21_24
        FROM '{master_p.as_posix()}'
        WHERE domestic_region NOT IN ('US', 'GB', 'UNKNOWN', 'XWW', 'XWG')
          AND startYear >= 2015
        GROUP BY domestic_region
        HAVING COUNT(*) >= 50 AND COUNT(CASE WHEN startYear >= 2021 THEN 1 END) >= 18
    """).df()

    def _score_vec(b, r, h):
        bn = np.clip((b - 5.8) / 1.5, 0.0, 1.0)
        rn = np.clip(r / 25.0, 0.0, 1.0)
        hn = np.clip(h / 2500.0, 0.0, 1.0)
        return 0.45 * bn + 0.35 * rn + 0.20 * hn

    win_df["score_15_24"] = _score_vec(win_df["bayes_15_24"], win_df["reach_15_24"], win_df["hours_15_24"])
    win_df["score_21_24"] = _score_vec(win_df["bayes_21_24"], win_df["reach_21_24"], win_df["hours_21_24"])
    spearman_rho = round(float(win_df["score_15_24"].rank().corr(win_df["score_21_24"].rank())), 3)
    top3_2021_2024 = [
        formatear_pais(c) for c in win_df.sort_values(by="score_21_24", ascending=False)["codigo_pais"].head(3).tolist()
    ]

    # ==========================================================================
    # 3. MATRIZ DE ESPECIALIZACIÓN CULTURAL PAÍS × GÉNERO
    # ==========================================================================
    c_list_sql = ",".join([f"'{c}'" for c in TARGET_COUNTRIES])
    df_cg = con.execute(f"""
        SELECT domestic_region, genres, bayesian_rating, num_regiones, netflix_horas_vistas
        FROM '{master_p.as_posix()}'
        WHERE startYear >= 2010
          AND domestic_region IN ({c_list_sql})
          AND genres IS NOT NULL
    """).df()
    con.close()

    matrix_rows = []
    z_matrix = []
    countries_labels = [formatear_pais(c) for c in TARGET_COUNTRIES]
    genres_labels_es = [traducir_generos(g) for g in TARGET_GENRES]
    flagship_by_country = {}

    for c_code in TARGET_COUNTRIES:
        sub_c = df_cg[df_cg["domestic_region"] == c_code]
        c_mean_bayes = float(sub_c["bayesian_rating"].mean()) if not sub_c.empty else 6.5
        c_mean_reach = float(sub_c["num_regiones"].mean()) if not sub_c.empty else 12.0

        row_scores = []
        best_g_score = -1.0
        best_g_info = None

        for g_en in TARGET_GENRES:
            grp_g = sub_c[sub_c["genres"].str.contains(g_en, case=False, na=False, regex=False)]
            cnt = len(grp_g)
            if cnt < 5:
                score, g_bayes, g_reach, g_hours_m = 45.0, c_mean_bayes, c_mean_reach, 0.0
            else:
                g_bayes = float(grp_g["bayesian_rating"].mean())
                g_reach = float(grp_g["num_regiones"].mean())
                g_hours_m = float(grp_g["netflix_horas_vistas"].sum()) / 1e6
                bayes_comp = max(0.0, min(1.0, (g_bayes - 5.9) / 1.4))
                lift_comp = max(-0.25, min(0.35, (g_bayes - c_mean_bayes) * 0.6))
                reach_comp = max(0.0, min(1.0, g_reach / 24.0))
                hours_comp = max(0.0, min(0.25, math.log10(1.0 + g_hours_m) / 14.0))
                score = round(min(99.0, max(25.0, (0.48 * bayes_comp + 0.32 * reach_comp + lift_comp + hours_comp) * 100.0)), 1)

            g_es = traducir_generos(g_en)
            row_scores.append(score)
            rec_item = {
                "codigo_pais": c_code,
                "pais": formatear_pais(c_code),
                "genre_en": g_en,
                "genre_es": g_es,
                "titulos": int(cnt),
                "rating_bayes": round(g_bayes, 2),
                "promedio_regiones": round(g_reach, 1),
                "horas_top10_m": round(g_hours_m, 1),
                "specialization_score": score
            }
            matrix_rows.append(rec_item)
            if score > best_g_score and cnt >= 8:
                best_g_score = score
                best_g_info = rec_item

        z_matrix.append(row_scores)
        if best_g_info:
            flagship_by_country[c_code] = {
                "genre_es": best_g_info["genre_es"],
                "score": best_g_info["specialization_score"],
                "rating_bayes": best_g_info["rating_bayes"],
                "titulos": best_g_info["titulos"]
            }

    pd.DataFrame(matrix_rows).to_parquet(
        PARQUET_DIR / "country_genre_specialization.parquet", engine="pyarrow", compression="snappy", index=False
    )

    result_payload = {
        "localization_association": {
            "method": "Emparejamiento exacto por estratos (CEM): país + género + lustro + formato + duración + reputación previa del director",
            "interpretation": "Asociación ajustada por covariables pre-estreno; no es un efecto causal.",
            "data_note": "Tanto num_idiomas (tratamiento) como num_regiones (resultado) provienen de title.akas de IMDb.",
            "pretreatment_covariates_only": True,
            "matched_treated_titles": matched_treated_n,
            "matched_control_titles": matched_control_n,
            "naive_diff_regions": round(naive_diff, 2),
            "naive_multiplier": round(naive_mult, 2),
            "adjusted_diff_regions": round(adj_diff, 2),
            "adjusted_ci95": [ci_95_low, ci_95_high],
            "adjusted_multiplier": round(adj_mult, 2),
            "t_stat": t_stat,
            "p_value_str": p_value_str,
            "confounding_explained_pct": confounding_share_pct,
            "by_country": country_adj_list
        },
        "window_sensitivity_2021_2024": {
            "spearman_rank_correlation": spearman_rho,
            "top3_strict_2021_2024": top3_2021_2024,
            "conclusion": f"Spearman ρ = {spearman_rho} entre el ranking 2015-2024 y el ranking solo 2021-2024 (período con Top 10 oficial)."
        },
        "genre_specialization": {
            "countries_codes": TARGET_COUNTRIES,
            "countries_labels": countries_labels,
            "genres_en": TARGET_GENRES,
            "genres_es": genres_labels_es,
            "z_matrix": z_matrix,
            "flagship_by_country": flagship_by_country
        }
    }

    (REPORTS_DIR / "localization_and_genre_matrix.json").write_text(
        json.dumps(result_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md_lines = [
        "# Localización multi-idioma y alcance regional: asociación ajustada por covariables pre-estreno\n",
        "## 1. ¿Los títulos con >= 4 idiomas llegan a más regiones que títulos comparables?\n",
        "- **Datos:** tratamiento `num_idiomas >= 4` y resultado `num_regiones`, ambos de `title.akas` (IMDb). Obras no anglo (sin US/GB) desde 2005.",
        "- **Ajuste:** se comparan títulos dentro del mismo estrato de país, género, lustro, formato, duración y reputación previa del director. No se usa `numVotes` porque se genera después del estreno.",
        f"- **Muestra emparejada:** `{matched_treated_n:,}` títulos con >= 4 idiomas vs. `{matched_control_n:,}` controles en los mismos estratos.",
        f"- **Diferencia cruda:** `+{naive_diff:.2f}` regiones. **Diferencia ajustada:** `+{adj_diff:.2f}` regiones (IC 95%: `[{ci_95_low}, {ci_95_high}]`, `t = {t_stat}`, p {p_value_str}; multiplicador `{adj_mult:.2f}x`).",
        "- **Cómo leerlo:** es una asociación ajustada, no un efecto causal. Puede haber confusores no observados (presupuesto de marketing, acuerdos de distribución, calidad) y ambas variables salen de la misma fuente.\n",
        "## 2. Sensibilidad a la ventana del Top 10 de Netflix (2015-2024 vs. 2021-2024)\n",
        f"- **Correlación de Spearman entre rankings:** `{spearman_rho}`.",
        f"- **Top 3 usando solo 2021-2024:** `{', '.join(top3_2021_2024)}`."
    ]
    (REPORTS_DIR / "localization_association_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[Asociación ajustada] +{adj_diff:.2f} regiones (t={t_stat}) | Spearman ventana 2021-2024 = {spearman_rho}.")
    return result_payload


if __name__ == "__main__":
    run_localization_and_genre_analytics()
