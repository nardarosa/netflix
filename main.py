"""
Orquestador del pipeline de análisis, modelos y recomendador para Netflix.
Permite ejecutar etapas individuales o el pipeline reproducible completo de punta a punta:

Uso:
    python main.py --all           # Ejecuta las 7 etapas completas (ingesta -> análisis -> evaluación y modelos)
    python main.py --stage 1       # Etapa 1: Ingesta con DuckDB, tipos chicos, Parquet y medición de memoria (tracemalloc)
    python main.py --stage 2       # Etapa 2: Joins 1:1, País Productor Real (sin sesgo alfabético/XWW), Directores (99.1%) y Bayes
    python main.py --stage 3       # Etapa 3: Evolución Histórica (VHS a Global SVOD, umbral unificado >=5 regiones)
    python main.py --stage 4       # Etapa 4: Matriz de Hubs, Co-Producciones Maduras, Joyas Low-Cost y Control Regulatorio (China/Rusia)
    python main.py --stage 5       # Etapa 5: Recomendador híbrido (contenido TF-IDF/LSA + filtrado colaborativo MovieLens + grafo de actores)
    python main.py --stage 6       # Etapa 6: Presupuestos en USD 2024 (CPI), sesgo de cobertura IMDb y asociación localización-alcance ajustada
    python main.py --stage 7       # Etapa 7: Evaluación leave-one-out con usuarios de MovieLens + modelos ML de inversión
"""

import argparse
import time

from config import REPORTS_DIR, PARQUET_DIR
from src.stage1_ingestion import run_stage1
from src.stage2_eda_cleaning import run_stage2
from src.stage3_history_trends import run_stage3
from src.stage4_hubs_decision import run_stage4
from src.stage5_recommender import run_stage5
from src.audit_budgets_and_bias import run_financial_and_bias_audit
from src.fetch_empirical_budgets import build_empirical_budgets_dataset
from src.localization_and_genre_analytics import run_localization_and_genre_analytics
from src.evaluate_recommender import run_offline_recommender_benchmark
from src.investment_ml_model import run_investment_ml_pipeline


def main():
    parser = argparse.ArgumentParser(description="Pipeline de Ciencia de Datos para Netflix")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3, 4, 5, 6, 7], help="Ejecutar una etapa específica (1 a 7)")
    parser.add_argument("--all", action="store_true", help="Ejecutar las 7 etapas en orden secuencial")

    args = parser.parse_args()
    run_all = args.all or (args.stage is None)

    t_start = time.time()
    print("=" * 78)
    print("PIPELINE DE CIENCIA DE DATOS — NETFLIX (PRODUCCIÓN INTERNACIONAL Y RECOMENDADOR)")
    print("=" * 78)

    if run_all or args.stage == 1:
        print("\n>>> ETAPA 1: Ingesta DuckDB, Profiling y Optimización Parquet")
        run_stage1()

    if run_all or args.stage == 2:
        print("\n>>> ETAPA 2: Limpieza, Desambiguación Homónima SQL, Países TMDB y Promedio Bayesiano")
        run_stage2()

    if run_all or args.stage == 3:
        print("\n>>> ETAPA 3: Evolución histórica del alcance internacional (1980-2024)")
        run_stage3()

    if run_all or args.stage == 4:
        print("\n>>> ETAPA 4: Identificación de Hubs Internacionales y Joyas Escondidas")
        run_stage4()

    if run_all or args.stage == 5:
        print("\n>>> ETAPA 5: Indexación del recomendador híbrido (TF-IDF + SVD + grafo de actores + MMR)")
        run_stage5()

    if run_all or args.stage == 6:
        print("\n>>> ETAPA 6: Presupuestos reales (USD 2024), sesgo de cobertura y asociación localización-alcance")
        if not (PARQUET_DIR / "empirical_movie_budgets.parquet").exists():
            build_empirical_budgets_dataset(max_extra_api_calls=120)
        run_financial_and_bias_audit(max_api_fetches=0)
        run_localization_and_genre_analytics()

    if run_all or args.stage == 7:
        print("\n>>> ETAPA 7: Evaluación Usuarios Reales MovieLens + Pipeline ML Dual de Inversión (Éxito, Internacionalización y Países)")
        run_offline_recommender_benchmark()
        run_investment_ml_pipeline()

    t_total = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"PIPELINE COMPLETO FINALIZADO EN {t_total:.2f} SEGUNDOS.")
    print(f"Parquets en: {PARQUET_DIR.resolve()}")
    print(f"Reportes en: {REPORTS_DIR.resolve()}")
    print("=" * 78)


if __name__ == "__main__":
    main()
