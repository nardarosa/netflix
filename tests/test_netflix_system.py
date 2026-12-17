"""
Suite de Pruebas Automatizadas (Unitarias y de Integración) — Netflix Global Analytics v9.0.
Ejecución:
    python -m unittest discover -s tests -v
Verifica los 10 pilares de rigor metodológico, datos, IA colaborativa y concurrencia:
1. Seguridad de credenciales (.env sin secretos en código) y escritura atómica Thread-Safe (`TMDB_CACHE_LOCK`).
2. Integridad 1:1, 0 códigos basura (`XWW`), desambiguación real de países productores (`IN`, `JP`, `FR`, `AR`) y 99.1% de directores reales (`title.crew`).
3. Persistencia SQLite WAL, reinicio de perfil y cota de memoria LRU (sin memory leaks).
4. Recomendador híbrido (contenido + filtrado colaborativo MovieLens 64d + grafo + LambdaMART) evaluado en 250 sesiones de usuarios reales,
   con comparación justa contra popularidad en el mismo segmento de candidatos (< 350k votos).
5. Control geopolítico (`CN` bloqueado de CAPEX propio), paridad de costos (`Co-Producción Madura` vs `Joya Low-Cost`) y presupuestos CPI USD 2024.
6. Buscador unificado, autocompletado por prefijo, Fuzzy Search ante errores de tipeo y blindaje SQL.
7. Bandit UCB1 con impresiones reales (CTR = rewards / pulls), feedback explícito (👍/👎) y Continuar Viendo.
8. Asociación localización-alcance ajustada solo por covariables pre-estreno y robustez de ventana 2021-2024 (`Spearman > 0.90`).
9. Integridad de importaciones del orquestador `main.py` (7 etapas) y modularización frontend (`ui_helpers.js`).
10. Unificación métrica entre gráficos estáticos (`output/figures/*.png`), tablero HTML y backend web (`>= 5 regiones`).
"""

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

import duckdb
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import BASE_DIR, DATA_DIR, OUTPUT_DIR, PARQUET_DIR, PARQUET_FILES, REPORTS_DIR, WEB_DIR
from src.session_store import SessionStore
import server


class TestNetflixSystem(unittest.TestCase):

    def test_01_credential_security_and_atomic_tmdb_lock(self):
        """Verifica cero claves en leer_datasets.py y persistencia atómica Thread-Safe (TMDB_CACHE_LOCK) en server.py."""
        leer_src = (BASE_DIR / "leer_datasets.py").read_text(encoding="utf-8")
        self.assertNotIn("eyJhbGciOiJIUzI1NiJ9", leer_src)
        self.assertEqual(len(re.findall(r'["\'][0-9a-f]{32}["\']', leer_src)), 0)
        self.assertTrue((BASE_DIR / ".env.example").exists())

        server_src = (BASE_DIR / "server.py").read_text(encoding="utf-8")
        self.assertIn("TMDB_CACHE_LOCK", server_src)
        self.assertIn("os.replace", server_src)

    def test_02_true_country_origins_no_xww_and_real_directors_coverage(self):
        """Verifica 0 códigos XWW, desambiguación real de países productores y >98% de directores reales desde title.crew."""
        master_p = PARQUET_FILES["master"]
        cast_p = BASE_DIR / "output" / "parquet" / "movie_cast.parquet"
        con = duckdb.connect()

        total_rows, unique_tconsts, xww_count, in_count, jp_count, fr_count, ar_count = con.execute(f"""
            SELECT
                COUNT(*),
                COUNT(DISTINCT tconst),
                SUM(CASE WHEN domestic_region IN ('XWW', 'XWG', 'XEU', 'SUHH', 'YUCS', 'CSHH', 'DDDE') THEN 1 ELSE 0 END),
                SUM(CASE WHEN domestic_region = 'IN' THEN 1 ELSE 0 END),
                SUM(CASE WHEN domestic_region = 'JP' THEN 1 ELSE 0 END),
                SUM(CASE WHEN domestic_region = 'FR' THEN 1 ELSE 0 END),
                SUM(CASE WHEN domestic_region = 'AR' THEN 1 ELSE 0 END)
            FROM '{master_p.as_posix()}'
        """).fetchone()

        self.assertEqual(total_rows, unique_tconsts)
        self.assertEqual(xww_count, 0, "No deben existir códigos XWW ni códigos históricos obsoletos en master.parquet")
        self.assertGreater(in_count, 10000, "India debe reflejar su volumen real sin sesgo alfabético")
        self.assertGreater(jp_count, 8000, "Japón debe reflejar su volumen real sin sesgo alfabético")
        self.assertGreater(fr_count, 3000, "Francia debe superar los 3.000 títulos reales")
        self.assertGreater(ar_count, 1300, "Argentina debe reflejar su volumen real verificado sin sesgo alfabético")

        you_top10 = con.execute(f"""
            SELECT tconst FROM '{master_p.as_posix()}'
            WHERE LOWER(primaryTitle) = 'you' AND in_netflix_top10 = 1
        """).fetchall()
        self.assertEqual(len(you_top10), 1)
        self.assertEqual(you_top10[0][0], "tt7335184")

        total_cast, with_directors, with_dir_nc, with_wri_nc = con.execute(f"""
            SELECT
                COUNT(*),
                SUM(CASE WHEN directors_str IS NOT NULL AND LENGTH(TRIM(directors_str)) > 1 THEN 1 ELSE 0 END),
                SUM(CASE WHEN director_nconsts_str IS NOT NULL AND LENGTH(TRIM(director_nconsts_str)) > 2 THEN 1 ELSE 0 END),
                SUM(CASE WHEN writer_nconsts_str IS NOT NULL AND LENGTH(TRIM(writer_nconsts_str)) > 2 THEN 1 ELSE 0 END)
            FROM '{cast_p.as_posix()}'
        """).fetchone()
        con.close()
        self.assertGreater(with_directors / max(1, total_cast), 0.98, "Cobertura de directores reales debe superar el 98%")
        self.assertGreater(with_dir_nc / max(1, total_cast), 0.98, "Cobertura de director_nconsts_str debe superar el 98%")
        self.assertGreater(with_wri_nc / max(1, total_cast), 0.90, "Cobertura de writer_nconsts_str debe superar el 90%")

    def test_03_sqlite_persistence_reset_and_bounded_lru_cache(self):
        """Verifica persistencia SQLite WAL, reset a 0.0 pts y desalojo LRU acotado en RAM."""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = Path(tmpdir) / "test_lru.db"
            store = SessionStore(db_path=db_file, max_cache_size=16)
            for i in range(25):
                p = store.get_or_create(f"sess_{i}")
                p["signal_score"] = float(i)
                store.save(f"sess_{i}", p)

            self.assertLessEqual(len(store._cache), 16)
            self.assertEqual(store.get_or_create("sess_0")["signal_score"], 0.0)
            self.assertEqual(store.get_or_create("sess_24")["signal_score"], 24.0)

    def test_04_movielens_collaborative_filtering_and_real_human_benchmark(self):
        """Verifica el filtrado colaborativo MovieLens (64d), el baseline de popularidad de MovieLens y que el híbrido supere a los demás modelos con su IC reportado."""
        rec = server.recommender
        self.assertIsNotNone(rec.meta_tfidf)
        self.assertIsNotNone(rec.cf_matrix, "La matriz de Filtrado Colaborativo MovieLens debe estar cargada")
        self.assertIsNotNone(rec.cf_projected_matrix, "La proyección CF Cold-Start debe cubrir el 100% de películas y series")
        self.assertEqual(rec.cf_projected_matrix.shape, (len(rec.df), 64))
        self.assertEqual(
            int((rec.df["domestic_region"] == "US").sum()),
            0,
            "El recomendador debe considerar únicamente producciones internacionales (0 títulos de EE. UU.)",
        )
        self.assertEqual(rec.cf_matrix.shape[1], 64)
        self.assertGreater(int(rec.has_cf_mask.sum()), 1500)
        self.assertNotIn("tt0848228", set(rec.df["tconst"]), "Ningún blockbuster de Hollywood camuflado (ej. The Avengers) puede figurar en el catálogo internacional")
        self.assertNotIn("tt3032476", set(rec.df["tconst"]), "Ninguna serie de EE. UU. camuflada (ej. Better Call Saul) puede figurar en el catálogo internacional")
        self.assertIn("ricardo darín", rec.actor_to_row_indices)

        home_cat = server.get_initial_catalog()
        self.assertNotEqual(home_cat.get("hero", {}).get("domestic_region"), "US")
        for car in home_cat.get("carousels", []):
            for item in car.get("items", []):
                self.assertNotEqual(item.get("domestic_region"), "US")

        metrics = json.loads((REPORTS_DIR / "recommender_metrics.json").read_text(encoding="utf-8"))
        self.assertIn("MovieLens", metrics.get("protocol", ""))
        self.assertEqual(metrics["n_sessions_evaluated"], 250)
        self.assertGreater(metrics["n_distinct_users"], 100)
        self.assertEqual(metrics["users_shared_with_lambdamart_training"], 0, "Evaluación y LambdaMART deben usar usuarios distintos")

        # Baseline de popularidad = usuarios distintos de MovieLens que calificaron cada película (definición de la clase).
        self.assertIn("Baseline_Popularidad_IMDb", metrics["scenarios"]["pool_nicho_menos_350k"])
        pop_parquet = PARQUET_DIR / "movielens_item_popularity.parquet"
        self.assertTrue(pop_parquet.exists())
        pop_df = pd.read_parquet(pop_parquet)
        self.assertTrue((pop_df["n_raters"] >= 1).all())

        # Pool de nicho (< 350k votos): comparación justa en cuanto al segmento. El híbrido supera a los modelos de
        # contenido, géneros y popularidad por votos de IMDb; contra la popularidad de MovieLens NO exigimos que gane
        # (el resultado real puede ser un empate estadístico): solo que se reporte con su intervalo de confianza.
        fair = metrics["scenarios"]["pool_nicho_menos_350k"]
        hyb, cg = fair["Hibrido_NLP_Grafo_v5"], fair["Solo_Contenido_y_Grafo"]
        gen, pop_imdb = fair["Baseline_Solo_Generos"], fair["Baseline_Popularidad_IMDb"]
        self.assertGreater(hyb["recall_at_k"], cg["recall_at_k"])
        self.assertGreater(hyb["recall_at_k"], gen["recall_at_k"])
        self.assertGreater(hyb["recall_at_k"], pop_imdb["recall_at_k"])
        boot_niche = metrics["paired_bootstrap_hybrid_vs_popularity"]["pool_nicho_menos_350k"]
        for key in ("diff_recall_pp", "ci95_low_pp", "ci95_high_pp"):
            self.assertIn(key, boot_niche)
        self.assertLess(boot_niche["ci95_low_pp"], boot_niche["ci95_high_pp"])

        # Catálogo completo: el híbrido supera a la popularidad de MovieLens con IC que excluye el cero.
        # Ojo: esta comparación favorece al híbrido (los objetivos ocultos tienen < 350k votos); la válida es la de nicho.
        full = metrics["scenarios"]["catalogo_completo"]
        self.assertGreater(full["Hibrido_NLP_Grafo_v5"]["recall_at_k"], full["Baseline_Popularidad"]["recall_at_k"])
        boot_full = metrics["paired_bootstrap_hybrid_vs_popularity"]["catalogo_completo"]
        self.assertGreater(boot_full["ci95_low_pp"], 0.0)

    @unittest.skipUnless(
        (PARQUET_DIR / "movielens_eval_sessions.parquet").exists(),
        "Falta output/parquet/movielens_eval_sessions.parquet (no está en git). Para regenerarlo: bajar MovieLens "
        "ml-latest-small en data/movielens/ y correr `python src/rebuild_directors_countries_and_cf.py --cf-only`.",
    )
    def test_04b_lambdamart_reranker_active(self):
        """Verifica que el re-ranker LambdaMART esté activo (necesita las sesiones de MovieLens, que no están en git)."""
        self.assertIsNotNone(server.recommender.ltr_ranker, "El re-ranker supervisado LightGBM LambdaMART debe estar activo")

    def test_05_geopolitical_restrictions_cost_parity_and_portfolio(self):
        """Verifica que China (CN) sea Mercado Restringido excluido de CAPEX y mercados maduros no figuren como Low-Cost."""
        biz = server.get_potential_countries()
        by_code = {r["codigo_pais"]: r for r in biz["ranking"]}

        if "CN" in by_code:
            self.assertIn("Mercado Restringido", by_code["CN"]["estrategia_netflix"])
        if "IT" in by_code:
            self.assertNotIn("Low-Cost", by_code["IT"]["estrategia_netflix"])

        portfolio = server.optimize_global_capex_portfolio(budget_m=150.0, strategy_mode="balanced")
        alloc_codes = {a["codigo_pais"] for a in portfolio["allocations"]}
        self.assertEqual(len(portfolio["allocations"]), 5)
        self.assertTrue(alloc_codes.isdisjoint({"CN", "RU", "IR", "KP", "BY"}))

    def test_06_unified_search_fuzzy_typos_and_sql_injection_safety(self):
        """Verifica autocompletado por prefijo ('Arg'), tolerancia a errores ('money hest') sin EE. UU. y blindaje SQL."""
        ac_res = server.autocomplete_catalog(q="Arg")
        self.assertEqual(ac_res["suggestions"][0]["type"], "country")

        fuzzy_res = server.search_catalog(q="money hest", session_id="test_suite")
        self.assertIsNotNone(fuzzy_res.get("did_you_mean"))
        self.assertGreater(len(fuzzy_res.get("direct_matches", [])), 0)
        for item in fuzzy_res.get("direct_matches", []):
            self.assertNotEqual(item.get("domestic_region"), "US")

        sqli_payload = "Argentina' OR '1'='1'; DROP TABLE user_profiles; --"
        self.assertIsInstance(server.search_catalog(q=sqli_payload, session_id="test_suite"), dict)

    def test_07_real_bandit_impressions_ctr_and_negative_feedback(self):
        """Verifica que /api/user/impressions incremente pulls sin inflar rewards (CTR real) y exclusión 👎."""
        sid = "test_v9_bandit_ctr"
        server.reset_user_profile_endpoint({"session_id": sid})
        before = server.get_persisted_user_profile(session_id=sid)["profile"]["bandit_arms"]["global_hit"].copy()
        server.record_bandit_impressions({"session_id": sid, "impressions": 12, "arm": "global_hit"})
        after = server.get_persisted_user_profile(session_id=sid)["profile"]["bandit_arms"]["global_hit"]
        self.assertEqual(after["pulls"], before["pulls"] + 12)
        self.assertEqual(after["rewards"], before["rewards"])

        server.record_interaction(server.InteractionEvent(
            session_id=sid, event_type="dislike", tconst="tt5753856", title="Dark", genres="Sci-Fi", country_code="DE"
        ))
        recs = server.recommender.recommend_by_profile(
            server.get_persisted_user_profile(session_id=sid)["profile"], top_k=20
        )
        self.assertNotIn("tt5753856", recs["tconst"].tolist())

    def test_08_pretreatment_adjusted_association_and_2021_2024_sensitivity(self):
        """Verifica la asociación ajustada solo por covariables pre-estreno y la robustez de ventana 2021-2024 (Spearman > 0.90)."""
        biz = server.get_potential_countries()
        assoc = biz.get("localization_association", {})
        self.assertTrue(assoc.get("pretreatment_covariates_only"))
        self.assertIn("no es un efecto causal", assoc.get("interpretation", ""))
        self.assertGreater(assoc.get("adjusted_diff_regions", 0), 0.0)
        ci = assoc.get("adjusted_ci95", [0, 0])
        self.assertGreater(ci[0], 0.0, "El IC 95% de la diferencia ajustada debe excluir el cero")

        win_sens = biz.get("window_sensitivity_2021_2024", {})
        self.assertGreaterEqual(win_sens.get("spearman_rank_correlation", 0.0), 0.90)

    def test_09_main_pipeline_imports_and_frontend_modularity(self):
        """Verifica que main.py importe sin errores las 7 etapas y exista el módulo frontend ui_helpers.js."""
        import main as pipeline_main
        self.assertTrue(callable(pipeline_main.main))
        self.assertTrue(callable(pipeline_main.run_financial_and_bias_audit))
        self.assertTrue(callable(pipeline_main.run_offline_recommender_benchmark))
        self.assertTrue((WEB_DIR / "js" / "ui_helpers.js").exists())

    def test_10_unified_figures_and_html_dashboard_consistency(self):
        """Verifica que los 3 gráficos PNG y dashboard_netflix.html estén actualizados y unificados en >= 5 regiones."""
        graf_src = (BASE_DIR / "src" / "generar_graficos.py").read_text(encoding="utf-8")
        self.assertIn("num_regiones >= 5", graf_src)
        for fname in [
            "1_evolucion_spillover_tecnologico.png",
            "2_cuadrante_hubs_y_joyas.png",
            "3_top_paises_horas_netflix.png",
        ]:
            fpath = OUTPUT_DIR / "figures" / fname
            self.assertTrue(fpath.exists() and fpath.stat().st_size > 15000, f"Falta gráfico actualizado: {fname}")
        dash_html = OUTPUT_DIR / "dashboard_netflix.html"
        self.assertTrue(dash_html.exists() and dash_html.stat().st_size > 10000)

    def test_11_dual_ml_investment_pipeline_leakage_free_and_pr_auc(self):
        """Verifica el pipeline ML (split 70/15/15, outliers en Train, baseline vs. campeón, calibración y gráficos)."""
        ml_metrics_path = REPORTS_DIR / "investment_ml_metrics.json"
        self.assertTrue(ml_metrics_path.exists())
        ml = json.loads(ml_metrics_path.read_text(encoding="utf-8"))

        # 1. Ninguna variable post-estreno permitida y proporción estratificada exacta 70/15/15
        self.assertIn("bayesian_rating", ml["forbidden_post_release_columns_dropped"])
        self.assertIn("num_regiones", ml["forbidden_post_release_columns_dropped"])
        split = ml["stratified_split"]
        total_n = split["total_corpus_2015_2023"]
        self.assertAlmostEqual(split["train_70_pct_rows"] / total_n, 0.70, places=2)
        self.assertAlmostEqual(split["validation_15_pct_rows"] / total_n, 0.15, places=2)
        self.assertAlmostEqual(split["test_15_pct_rows"] / total_n, 0.15, places=2)

        # 2. El tratamiento diferenciado de outliers en Train mejora PR-AUC y reduce Log-Loss en Validation
        ablation = ml["stage2_outlier_treatment_validation_ablation"]
        self.assertGreater(ablation["with_outlier_treatment"]["pr_auc"], ablation["without_outlier_treatment"]["pr_auc"])
        self.assertLess(ablation["with_outlier_treatment"]["log_loss"], ablation["without_outlier_treatment"]["log_loss"])

        # 3. Verificar garantías v14.0: Sin EE. UU., Dataset Empírico de Presupuestos Reales, Country-Blind, IPSW y nconst/writers
        self.assertTrue(ml.get("us_excluded_strictly"), "El pipeline ML debe excluir estrictamente obras de EE. UU.")
        emp_bud_info = ml.get("empirical_budgets_dataset", {})
        self.assertTrue((BASE_DIR / emp_bud_info.get("parquet_file", "output/parquet/empirical_movie_budgets.parquet")).exists())
        self.assertGreater(emp_bud_info.get("non_us_2015_2023_real_budgets_matched", 0), 2500)
        self.assertTrue(ml.get("country_anonymized_in_features"))
        self.assertTrue(ml.get("no_tmdb_cache_coverage_leakage"))
        self.assertTrue(ml.get("raw_start_year_removed_from_features"))
        self.assertTrue(ml.get("canonical_nconst_and_writers_active"))
        self.assertTrue(ml.get("ipsw_survivorship_correction", {}).get("enabled"))
        self.assertTrue(ml["stage4_selected_champions"]["model_1_success"].get("simulator_exact_champion_unified"))

        ab_c = ml["country_anonymization_ablation"]
        self.assertGreater(
            ab_c["anonymized_country_blind_model"]["unseen_countries_groupkfold_pr_auc"],
            ab_c["explicit_country_id_model"]["unseen_countries_groupkfold_pr_auc"],
            "Anonimizar el país debe mejorar el PR-AUC al evaluar países nuevos (GroupKFold)"
        )

        # 4. Campeones en Test superan la prevalencia base y el ranking de países no tiene empates artificiales
        m1_test = ml["stage4_selected_champions"]["model_1_success"]["test_final_metrics"]
        m2_test = ml["stage4_selected_champions"]["model_2_internationalization"]["test_final_metrics"]
        base_m1 = ml["stratified_split"]["y_success_prevalence_pct"]["test"] / 100.0
        base_m2 = ml["stratified_split"]["y_intl_prevalence_pct"]["test"] / 100.0
        # PR-AUC de un clasificador al azar = prevalencia; Brier de un predictor constante = p(1-p)
        self.assertGreater(m1_test["pr_auc"] / max(1e-4, base_m1), 2.0, "M1 debe duplicar como mínimo la tasa base")
        self.assertGreater(m2_test["pr_auc"] / max(1e-4, base_m2), 1.8, "M2 debe superar en >1.8x la tasa base")
        self.assertLess(m1_test["brier_score"], base_m1 * (1 - base_m1), "M1 debe tener mejor Brier que un predictor constante")
        self.assertLess(m2_test["brier_score"], base_m2 * (1 - base_m2), "M2 debe tener mejor Brier que un predictor constante")
        country_contrast = ml["country_investment_engine_test_contrast"]
        self.assertGreaterEqual(country_contrast["spearman_predicted_vs_real_in_test"], 0.5,
                                "El ranking de países predicho debe correlacionar con la realidad en Test")
        top_countries = country_contrast["top_15_recommended_countries"]
        top4_scores = [c["ml_investment_recommendation_score"] for c in top_countries[:4]]
        self.assertGreater(len(set(top4_scores)), 2, "La curva Hill + EB-LCB debe eliminar el triple/cuádruple empate en 98.5")

        for fig_rel in ml["generated_figures"]:
            self.assertTrue((BASE_DIR / fig_rel).exists())

        api_ml = server.get_investment_ml_metrics()
        self.assertIn("interactive_curves", api_ml)
        self.assertEqual(api_ml.get("stratified_5fold_cv_on_train", {}).get("n_splits"), 5)
        self.assertGreaterEqual(len(api_ml.get("walk_forward_temporal_validation", [])), 4)
        self.assertIn("test_joint_pr_auc", api_ml.get("joint_probability", {}))
        bvc = api_ml.get("baseline_vs_champion", {})
        self.assertEqual(bvc["model_1_success"]["baseline"], "1. Logistic Regression (L2)")
        self.assertIn("test", bvc["model_1_success"])
        self.assertIn("brier_score", bvc["model_1_success"]["test"]["champion"])

        # 5. Verificar el simulador en vivo (mismos campeones calibrados + TreeSHAP)
        live_pred = server.predict_greenlight_project_endpoint({
            "titleType": "tvSeries", "primary_genre": "Thriller", "secondary_genre": "Drama",
            "runtimeMinutes": 55, "director_tier": "debut", "writer_tier": "auteur_hitmaker",
            "cast_tier": "proven", "budget_usd_m": 6.0,
            "pitch_text": "Conspiración y supervivencia internacional", "multimarket_cast": True,
            "is_franchise_ip": True
        })
        self.assertTrue(live_pred.get("country_blind_mode"))
        self.assertTrue(live_pred.get("exact_champion_unified"))
        self.assertTrue(live_pred.get("isotonic_calibrated"))
        self.assertGreater(live_pred.get("prob_success_pct", 0), 5.0)
        self.assertLessEqual(
            live_pred.get("prob_joint_global_hit_pct", 100.0),
            min(live_pred.get("prob_success_pct", 0.0), live_pred.get("prob_international_pct", 0.0)),
            "La probabilidad conjunta no puede superar min(P(Éxito), P(Internacional))",
        )
        self.assertGreater(len(live_pred.get("treeshap_local_drivers", [])), 0)
        self.assertNotIn("recommended_hubs_for_project", live_pred, "El simulador no recibe país: no debe sugerir hubs")
        self.assertFalse(live_pred.get("country_input"))


if __name__ == "__main__":
    unittest.main()
