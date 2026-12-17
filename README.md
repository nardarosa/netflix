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
| Recomendador | `src/stage5_recommender.py`, `src/actor_graph.py`, `src/evaluate_recommender.py`, `src/ml_popularity.py` | Híbrido contenido + filtrado colaborativo + grafo de actores + LambdaMART, evaluado contra la popularidad de MovieLens (usuarios que calificaron cada película) y, como referencia, la popularidad por votos de IMDb |
| Auditoría | `src/top10_validation.py` | Mide los homónimos del cruce Top 10 - catálogo (`top10_homonyms_audit.md`) |
| App | `server.py`, `run_app.py`, `web/` | FastAPI + frontend: catálogo, recomendaciones, ranking de países y simulador de proyectos |
| Tests | `tests/test_netflix_system.py` | 12 tests de integridad de datos, métricas y app (en un clon limpio se saltea 1, el de LambdaMART, hasta regenerar las sesiones de MovieLens) |

## Cómo correrlo

```bash
pip install -r requirements.txt        # fija scikit-learn==1.7.0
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

**Reproducibilidad y git.** `output/parquet/movielens_eval_sessions.parquet` (historial por usuario de MovieLens) **salió de git**
(`git rm --cached`, está en `.gitignore`) y sigue en el disco local. Después de clonar hay que descargar
`ml-latest-small` en `data/movielens/` y correr `python src/rebuild_directors_countries_and_cf.py --cf-only` para
recrearlo. Se usa todo `ml-latest-small`, pero solo el 8,11 % de sus calificaciones cae en el catálogo internacional;
`ml-latest` completo no se descargó por su tamaño.

**Resultado principal del recomendador (250 sesiones, 160 usuarios).** En el segmento de nicho (< 350k votos) el híbrido
y la popularidad de MovieLens **empatan** en Recall@10 (14,4 % vs. 15,2 %; −0,8 p.p., IC 95 % −6,8 a +5,2). En el catálogo
completo da 13,6 % vs. 5,2 % (+8,4 p.p., IC +3,2 a +13,6), pero esa comparación favorece al híbrido: las películas
ocultas siempre tienen menos de 350k votos y nunca son de las más votadas, que son las que recomienda la popularidad. La
comparación válida es la de nicho (empate). En Recall@100 la popularidad gana (50,0 % vs. 33,6 %). La ventaja a defender
del híbrido es la cobertura (35 % del catálogo vs. 0,8 %); además supera a solo géneros y a contenido + grafo. Detalle en `HALLAZGOS_Y_DECISION.md` y `output/reports/recommender_evaluation.md`.

Para usar la API de TMDB en vivo, copiar `.env.example` a `.env` y completar la clave (opcional).
