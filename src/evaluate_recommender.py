"""
Evaluación offline del recomendador con usuarios reales de MovieLens (leave-one-out temporal).

Protocolo:
* Cada sesión = historial de un usuario real de MovieLens (películas que calificó >= 3.5, en orden cronológico)
  y un objetivo oculto: una película posterior que le gustó. Esos pares (usuario, objetivo) se excluyeron
  antes de entrenar el filtrado colaborativo, así el modelo nunca vio la respuesta.
* Se evalúan las primeras 250 sesiones válidas del parquet; el re-ranker LambdaMART se entrena con las
  sesiones siguientes, que pertenecen a otros usuarios (se verifica que no haya usuarios compartidos).
* Los objetivos ocultos de `movielens_eval_sessions.parquet` se eligieron con < 350.000 votos en IMDb
  (ver `src/rebuild_directors_countries_and_cf.py`). Por eso se reportan DOS escenarios:
    - `catalogo_completo`: todos los modelos rankean los 1.776 títulos con señal MovieLens.
    - `pool_nicho_menos_350k`: todos los modelos rankean solo títulos con < 350k votos, el mismo segmento del
      que salen los objetivos. Es la comparación justa contra "lo más popular": popularidad recomienda lo más
      votado dentro de ese segmento en lugar de 10 blockbusters que nunca pueden ser el objetivo.

Modelos comparados: popularidad, solo géneros, contenido + grafo de actores, e híbrido (contenido + CF + grafo
+ re-ranking LambdaMART).
"""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import PARQUET_DIR, REPORTS_DIR
from src.stage5_recommender import CrossBorderRecommender
from src.ml_popularity import movielens_popularity_scores

NICHE_MAX_VOTES = 350_000
EVAL_SESSIONS = 250
MODEL_LABELS = {
    "Baseline_Popularidad": "Popularidad MovieLens (más usuarios que la calificaron)",
    "Baseline_Popularidad_IMDb": "Popularidad IMDb (más votos y mejor puntuada; referencia anterior)",
    "Baseline_Solo_Generos": "Solo géneros",
    "Solo_Contenido_y_Grafo": "Contenido (TF-IDF + LSA) + grafo de actores",
    "Hibrido_NLP_Grafo_v5": "Híbrido: contenido + CF MovieLens + grafo + LambdaMART",
}


def _metrics_for_scores(score_arrays: dict, targets: list[int], genre_matrix, pool_size: int, k: int, mask=None) -> dict:
    """Calcula Recall@k, NDCG@k, diversidad intra-lista y cobertura para un conjunto de scores por sesión."""
    out = {}
    for m_name, per_session in score_arrays.items():
        hits, ndcgs, divs, rec_set, hit_vec = 0, [], [], set(), []
        for scores, target_idx in zip(per_session, targets):
            sc = scores.copy()
            if mask is not None:
                sc[~mask] = -np.inf
            top = [int(x) for x in np.argsort(sc)[::-1][:k]]
            rec_set.update(top)
            hit_vec.append(1 if target_idx in top else 0)
            if target_idx in top:
                hits += 1
                ndcgs.append(1.0 / math.log2(top.index(target_idx) + 2))
            else:
                ndcgs.append(0.0)
            pair_sim = cosine_similarity(genre_matrix[top])
            divs.append(1.0 - float((pair_sim.sum() - k) / max(1, k * (k - 1))))
        n = max(1, len(targets))
        out[m_name] = {
            "label": MODEL_LABELS[m_name],
            "hits": hits,
            "recall_at_k": round(hits / n * 100, 2),
            "ndcg_at_k": round(float(np.mean(ndcgs)), 4),
            "intra_list_diversity": round(float(np.mean(divs)) * 100, 1),
            "catalog_coverage_pct": round(len(rec_set) / pool_size * 100, 2),
            "_hit_vector": hit_vec,
        }
    return out


def _paired_bootstrap_diff(hits_a: list[int], hits_b: list[int], n_boot: int = 5000, seed: int = 42) -> dict:
    """IC 95% bootstrap pareado (remuestreando sesiones) de la diferencia de Recall@k entre dos modelos."""
    a, b = np.asarray(hits_a, dtype=float), np.asarray(hits_b, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(n_boot, len(a)))
    diffs = (a[idx].mean(axis=1) - b[idx].mean(axis=1)) * 100
    return {
        "diff_recall_pp": round(float((a.mean() - b.mean()) * 100), 2),
        "ci95_low_pp": round(float(np.percentile(diffs, 2.5)), 2),
        "ci95_high_pp": round(float(np.percentile(diffs, 97.5)), 2),
        "share_bootstrap_diff_le_0_pct": round(float(np.mean(diffs <= 0) * 100), 2),
    }


def run_offline_recommender_benchmark(max_sessions: int = EVAL_SESSIONS, k: int = 10) -> dict:
    rec = CrossBorderRecommender()
    df = rec.df

    sessions_p = PARQUET_DIR / "movielens_eval_sessions.parquet"
    if not sessions_p.exists():
        raise FileNotFoundError("Ejecutá primero src/rebuild_directors_countries_and_cf.py para generar las sesiones MovieLens.")
    sess_df = pd.read_parquet(sessions_p)

    cf_mask = rec.has_cf_mask if rec.has_cf_mask is not None else (df["numVotes"] >= 5000).values
    eval_indices = np.where(cf_mask)[0]
    df_eval = df.iloc[eval_indices].reset_index(drop=True)
    tc_to_eval_idx = dict(zip(df_eval["tconst"].tolist(), range(len(df_eval))))

    meta_eval = rec.meta_tfidf[eval_indices]
    lsa_eval = rec.lsa_matrix[eval_indices]
    cf_eval = rec.cf_matrix[eval_indices] if rec.cf_matrix is not None else None
    genre_matrix = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b").fit_transform(
        df_eval["genres"].fillna("").str.replace(",", " ")
    )

    eval_actor_idx: dict[str, list] = {}
    for r_i, raw_a in enumerate(df_eval["actors_str"].tolist()):
        if raw_a:
            for a in raw_a.split(","):
                ac = a.strip().lower()
                if ac and ac != "nan":
                    eval_actor_idx.setdefault(ac, []).append(r_i)
    eval_actor_idx = {key: np.array(v, dtype=np.int32) for key, v in eval_actor_idx.items()}

    # Sesiones válidas: objetivo dentro del pool y al menos 3 títulos de historial dentro del pool.
    valid_rows = []
    for row_i, r in sess_df.iterrows():
        h_tcs = [x for x in str(r["history_tconsts"]).split(",") if x in tc_to_eval_idx]
        if str(r["target_tconst"]) in tc_to_eval_idx and len(h_tcs) >= 3:
            valid_rows.append((row_i, int(r["user_id"]), [tc_to_eval_idx[x] for x in h_tcs], tc_to_eval_idx[str(r["target_tconst"])]))
    eval_rows = valid_rows[:max_sessions]
    ltr_rows = valid_rows[max_sessions:]
    eval_users = {u for _, u, _, _ in eval_rows}
    ltr_users = {u for _, u, _, _ in ltr_rows}
    shared_users = len(eval_users & ltr_users)

    print(
        f"\n[Eval MovieLens] {len(eval_rows)} sesiones de {len(eval_users)} usuarios distintos "
        f"sobre {len(df_eval):,} títulos (@K={k}). Usuarios compartidos con el entrenamiento LambdaMART: {shared_users}"
    )

    votes = df_eval["numVotes"].values
    niche_mask = votes < NICHE_MAX_VOTES
    bayes_norm = (df_eval["bayesian_rating"].values / 10.0).astype(np.float32)
    log_votes = (np.log1p(votes) / np.log1p(votes.max())).astype(np.float32)
    pop_scores_imdb = 0.65 * log_votes + 0.35 * bayes_norm
    # Baseline principal (definición de la clase): usuarios distintos de MovieLens que calificaron cada película
    pop_scores_movielens = movielens_popularity_scores(df_eval["tconst"].tolist(), tie_break_log_votes=log_votes)

    score_arrays = {m: [] for m in MODEL_LABELS}
    targets = []
    for _, _, history_idxs, target_idx in eval_rows:
        hist_set = set(history_idxs)
        targets.append(target_idx)

        # 1. Popularidad (MovieLens = baseline principal; IMDb = referencia anterior)
        s_pop = pop_scores_movielens.astype(np.float64).copy()
        s_pop_imdb = pop_scores_imdb.astype(np.float64).copy()

        # 2. Solo géneros
        u_gen = np.asarray(genre_matrix[history_idxs].mean(axis=0))
        s_gen = 0.78 * cosine_similarity(u_gen, genre_matrix).flatten() + 0.22 * bayes_norm

        # 3. Contenido + grafo de actores (sin filtrado colaborativo)
        u_meta = np.asarray(meta_eval[history_idxs].mean(axis=0))
        sim_meta = cosine_similarity(u_meta, meta_eval).flatten()
        u_lsa = lsa_eval[history_idxs].mean(axis=0)
        u_lsa_norm = np.linalg.norm(u_lsa)
        sim_lsa = np.clip(lsa_eval @ (u_lsa / u_lsa_norm), 0.0, 1.0) if u_lsa_norm > 1e-6 else sim_meta
        sim_content = 0.70 * sim_meta + 0.30 * sim_lsa
        session_actors: dict[str, float] = {}
        for h in history_idxs:
            for a in [x.strip() for x in str(df_eval.loc[h, "actors_str"]).split(",") if x.strip()]:
                session_actors[a] = session_actors.get(a, 0.0) + 5.0
        propagated = rec.actor_graph.propagate_actor_affinity(session_actors, decay_hop=0.38, top_k_neighbors=8)
        actor_boost = np.zeros(len(df_eval), dtype=np.float32)
        for act, w in list(session_actors.items())[:6]:
            r_idxs = eval_actor_idx.get(act.lower())
            if r_idxs is not None:
                actor_boost[r_idxs] += min(0.30, w * 0.04)
        for co_act, info in propagated.items():
            r_idxs = eval_actor_idx.get(co_act.lower())
            if r_idxs is not None:
                actor_boost[r_idxs] += min(0.20, info["score"] * 0.04)
        s_cg = 0.58 * sim_content + 0.24 * bayes_norm + 0.18 * actor_boost

        # 4. Híbrido: pre-score (contenido + CF + grafo) y re-ranking LambdaMART sobre los 220 mejores candidatos
        feats_u, pre_hyb = rec.compute_session_candidate_features(
            history_idxs, df_eval, meta_eval, lsa_eval, cf_eval, genre_matrix, bayes_norm, log_votes, eval_actor_idx
        )
        s_hyb = pre_hyb.astype(np.float64).copy()
        if rec.ltr_ranker is not None:
            cand_pool = np.argsort(pre_hyb)[::-1][:220]
            cand_pool = cand_pool[pre_hyb[cand_pool] > -5.0]
            ltr_raw = rec.ltr_ranker.predict(feats_u[cand_pool])
            ltr_norm = (ltr_raw - ltr_raw.min()) / max(1e-6, ltr_raw.max() - ltr_raw.min())
            p_c = pre_hyb[cand_pool]
            pre_norm = (p_c - p_c.min()) / max(1e-6, p_c.max() - p_c.min())
            s_hyb[cand_pool] = 10.0 + 0.52 * pre_norm + 0.48 * ltr_norm

        for m_name, arr in [
            ("Baseline_Popularidad", s_pop),
            ("Baseline_Popularidad_IMDb", s_pop_imdb),
            ("Baseline_Solo_Generos", s_gen),
            ("Solo_Contenido_y_Grafo", s_cg),
            ("Hibrido_NLP_Grafo_v5", s_hyb),
        ]:
            arr = np.asarray(arr, dtype=np.float64)
            for h in hist_set:
                arr[h] = -np.inf  # nunca recomendar algo que el usuario ya vio
            score_arrays[m_name].append(arr)

    full_metrics = _metrics_for_scores(score_arrays, targets, genre_matrix, len(df_eval), k)
    niche_metrics = _metrics_for_scores(score_arrays, targets, genre_matrix, int(niche_mask.sum()), k, mask=niche_mask)

    hyb_vs_pop = {
        sc: _paired_bootstrap_diff(mm["Hibrido_NLP_Grafo_v5"]["_hit_vector"], mm["Baseline_Popularidad"]["_hit_vector"])
        for sc, mm in [("catalogo_completo", full_metrics), ("pool_nicho_menos_350k", niche_metrics)]
    }
    hyb_vs_pop_imdb = {
        sc: _paired_bootstrap_diff(mm["Hibrido_NLP_Grafo_v5"]["_hit_vector"], mm["Baseline_Popularidad_IMDb"]["_hit_vector"])
        for sc, mm in [("catalogo_completo", full_metrics), ("pool_nicho_menos_350k", niche_metrics)]
    }
    hyb_vs_cg = _paired_bootstrap_diff(
        niche_metrics["Hibrido_NLP_Grafo_v5"]["_hit_vector"], niche_metrics["Solo_Contenido_y_Grafo"]["_hit_vector"]
    )
    for mm in (full_metrics, niche_metrics):
        for v in mm.values():
            v.pop("_hit_vector", None)

    target_votes = votes[np.array(targets)] if targets else np.array([0])
    summary = {
        "protocol": "MovieLens leave-one-out temporal con usuarios reales (pares objetivo excluidos del entrenamiento CF)",
        "n_sessions_evaluated": len(eval_rows),
        "n_distinct_users": len(eval_users),
        "users_shared_with_lambdamart_training": shared_users,
        "k": k,
        "pool_titles": int(len(df_eval)),
        "niche_threshold_votes": NICHE_MAX_VOTES,
        "pool_titles_niche": int(niche_mask.sum()),
        "pool_titles_popular_350k_plus": int((~niche_mask).sum()),
        "target_votes_median": int(np.median(target_votes)),
        "target_votes_max": int(np.max(target_votes)),
        "targets_selection_note": (
            "Los objetivos ocultos del parquet de sesiones se seleccionaron con < 350k votos IMDb, por eso "
            "en 'catalogo_completo' la popularidad casi no puede acertar. 'pool_nicho_menos_350k' es la comparación justa."
        ),
        # Compatibilidad con la app: `models` = catálogo completo
        "models": full_metrics,
        "scenarios": {
            "catalogo_completo": full_metrics,
            "pool_nicho_menos_350k": niche_metrics,
        },
        "popularity_baseline_definition": (
            "Baseline_Popularidad = cantidad de usuarios distintos de MovieLens que calificaron la película "
            "(calificaciones de entrenamiento, sin los pares objetivo). Baseline_Popularidad_IMDb = votos y rating de IMDb "
            "(referencia anterior)."
        ),
        "paired_bootstrap_hybrid_vs_popularity": hyb_vs_pop,
        "paired_bootstrap_hybrid_vs_popularity_imdb": hyb_vs_pop_imdb,
        "paired_bootstrap_hybrid_vs_content_graph_niche": hyb_vs_cg,
    }

    json_out = REPORTS_DIR / "recommender_metrics.json"
    md_out = REPORTS_DIR / "recommender_evaluation.md"
    json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    def _table(metrics: dict) -> str:
        rows = ["| Modelo | Recall@10 | NDCG@10 | Diversidad intra-lista | Cobertura |", "| :--- | :---: | :---: | :---: | :---: |"]
        for m in MODEL_LABELS:
            r = metrics[m]
            rows.append(f"| {r['label']} | {r['recall_at_k']}% ({r['hits']}/{len(eval_rows)}) | {r['ndcg_at_k']} | {r['intra_list_diversity']}% | {r['catalog_coverage_pct']}% |")
        return "\n".join(rows)

    md_text = f"""# Evaluación offline del recomendador (MovieLens, usuarios reales)

* **Sesiones evaluadas:** {len(eval_rows)} sesiones de **{len(eval_users)} usuarios distintos** de MovieLens.
  El re-ranker LambdaMART se entrenó con {len(ltr_rows)} sesiones de {len(ltr_users)} usuarios diferentes
  (usuarios compartidos: {shared_users}).
* **Sin fuga:** cada objetivo oculto se quitó de la matriz de ratings antes de entrenar el filtrado colaborativo.
* **Candidatos:** {len(df_eval):,} títulos internacionales con señal MovieLens; {int((~niche_mask).sum())} tienen
  >= 350k votos y {int(niche_mask.sum()):,} tienen menos.
* **Importante:** los objetivos ocultos se eligieron con < 350k votos (mediana {int(np.median(target_votes)):,}).
  Por eso se reportan dos escenarios.

## Escenario A: catálogo completo ({len(df_eval):,} candidatos)

**Ojo: esta comparación favorece al híbrido.** Los objetivos ocultos siempre tienen menos de 350k votos
(máximo {int(np.max(target_votes)):,}), así que nunca son de las películas más votadas, que son justo las que recomienda
la popularidad. Por eso la ventaja del híbrido acá no cuenta como victoria: la comparación válida es la del escenario B
(nicho), que da empate.

{_table(full_metrics)}

## Escenario B: pool de nicho, < 350k votos ({int(niche_mask.sum()):,} candidatos) — comparación justa contra popularidad

{_table(niche_metrics)}

## ¿La diferencia es robusta? (bootstrap pareado, 5.000 remuestreos de sesiones)

* Híbrido vs. popularidad MovieLens (pool de nicho): {hyb_vs_pop['pool_nicho_menos_350k']['diff_recall_pp']} p.p.
  (IC 95%: {hyb_vs_pop['pool_nicho_menos_350k']['ci95_low_pp']} a {hyb_vs_pop['pool_nicho_menos_350k']['ci95_high_pp']} p.p.)
* Híbrido vs. popularidad MovieLens (catálogo completo): {hyb_vs_pop['catalogo_completo']['diff_recall_pp']} p.p.
  (IC 95%: {hyb_vs_pop['catalogo_completo']['ci95_low_pp']} a {hyb_vs_pop['catalogo_completo']['ci95_high_pp']} p.p.).
  Comparación que favorece al híbrido (ver escenario A); no se usa como victoria.
* Híbrido vs. popularidad IMDb (pool de nicho, referencia anterior): {hyb_vs_pop_imdb['pool_nicho_menos_350k']['diff_recall_pp']} p.p.
  (IC 95%: {hyb_vs_pop_imdb['pool_nicho_menos_350k']['ci95_low_pp']} a {hyb_vs_pop_imdb['pool_nicho_menos_350k']['ci95_high_pp']} p.p.)
* Híbrido vs. contenido + grafo (pool de nicho): {hyb_vs_cg['diff_recall_pp']} p.p.
  (IC 95%: {hyb_vs_cg['ci95_low_pp']} a {hyb_vs_cg['ci95_high_pp']} p.p.)

**Definición de popularidad.** El baseline principal es el de la clase: cuántos usuarios distintos de MovieLens
calificaron cada película, contados con las calificaciones de entrenamiento (sin los pares objetivo ocultos).
La popularidad por votos de IMDb queda como referencia, porque recomienda blockbusters que por construcción
nunca son el objetivo en el escenario A.

**Ventaja a defender: la cobertura.** El híbrido llega a recomendar el {niche_metrics['Hibrido_NLP_Grafo_v5']['catalog_coverage_pct']}% del catálogo
de nicho; la popularidad MovieLens, el {niche_metrics['Baseline_Popularidad']['catalog_coverage_pct']}%.
"""
    md_out.write_text(md_text, encoding="utf-8")
    print(f"[Eval MovieLens] Resultados guardados en {json_out.name}")
    print(json.dumps({sc: {m: v["recall_at_k"] for m, v in mm.items()} for sc, mm in summary["scenarios"].items()}, indent=2))
    return summary


if __name__ == "__main__":
    run_offline_recommender_benchmark()
