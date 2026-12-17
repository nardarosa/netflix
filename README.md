# Netflix: dónde invertir en producción internacional y cómo asegurar que se descubra

Trabajo final de Ciencia de Datos. Respondemos una decisión central:
**¿En qué países y con qué tipo de proyectos debería Netflix invertir en producción internacional, y cómo
hacer que esos títulos lleguen a los usuarios correctos?**

* **Hallazgos, recomendación y limitaciones:** [`HALLAZGOS_Y_DECISION.md`](HALLAZGOS_Y_DECISION.md)
* **Fuentes de datos y archivos procesados:** [`DATOS.md`](DATOS.md)
* **Consigna y apuntes:** `Entrevista para Netflix.md`

Todos los números de los documentos salen de `output/reports/*.json` y `output/reports/*.md`, que genera el código.

## Qué hay en el repo

| Parte | Archivos | Qué hace |
| :--- | :--- | :--- |
| Ingesta y memoria | `src/stage1_ingestion.py` | TSV.gz de IMDb y Top 10 de Netflix a Parquet con DuckDB; mide el pico de memoria (`tracemalloc`) |
| Limpieza y tabla maestra | `src/stage2_eda_cleaning.py`, `src/rebuild_directors_countries_and_cf.py`, `src/fetch_empirical_budgets.py` | Joins 1:1 por `tconst`, país de origen verificado, rating bayesiano, presupuestos reales en USD 2024 |
| Tendencias | `src/stage3_history_trends.py`, `src/localization_and_genre_analytics.py`, `src/audit_budgets_and_bias.py` | Evolución por era, asociación localización-alcance, costos y sesgo de cobertura |
| Decisión por país | `src/stage4_hubs_decision.py`, `src/investment_ml_model.py` | Matriz de hubs y modelos ML de éxito e internacionalización |
| Recomendador | `src/stage5_recommender.py`, `src/actor_graph.py`, `src/evaluate_recommender.py` | Híbrido contenido + filtrado colaborativo + grafo de actores + LambdaMART, evaluado contra popularidad |
| App | `server.py`, `run_app.py`, `web/` | FastAPI + frontend: catálogo, recomendaciones, ranking de países y simulador de proyectos |
| Tests | `tests/test_netflix_system.py` | 11 tests de integridad de datos, métricas y app |

## Cómo correrlo

```bash
pip install -r requirements.txt
python run_app.py                      # app en http://127.0.0.1:8000
python -m unittest discover -s tests -v
```

Re-ejecutar partes del análisis con los parquets que ya están en `output/parquet/`:

```bash
python src/rebuild_directors_countries_and_cf.py --cf-only  # sesiones + CF desde data/movielens/ml-latest-small
python src/evaluate_recommender.py     # evaluación del recomendador -> output/reports/recommender_metrics.json
python src/investment_ml_model.py      # modelos ML -> output/reports/investment_ml_metrics.json
python src/stage1_ingestion.py --profile-only   # perfil de memoria -> output/reports/mem_profile_report.json
python main.py --all                   # pipeline completo (requiere los .tsv.gz de IMDb y MovieLens en data/)
```

Para usar la API de TMDB en vivo, copiar `.env.example` a `.env` y completar la clave (opcional).
