# Datos utilizados

Este documento lista cada fuente de datos del proyecto, de dónde se descargó, qué aporta y en qué archivo
procesado termina. Todos los análisis y modelos leen de `output/parquet/` (formato columnar, compresión Snappy).

## 1. Fuentes originales

| # | Fuente | URL de origen | Qué aporta | Dónde se guarda |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **IMDb Non-Commercial Datasets** (7 archivos `.tsv.gz`) | https://datasets.imdbws.com/ (documentación: https://developer.imdb.com/non-commercial-datasets/) | Qué existe y cómo se votó: títulos, tipo, año, duración, géneros (`title.basics`), rating y votos (`title.ratings`), títulos regionales e idiomas (`title.akas`), directores y guionistas (`title.crew`), elenco (`title.principals`), personas (`name.basics`) y episodios (`title.episode`). Claves: `tconst` (título) y `nconst` (persona). | `data/*.tsv.gz` (no se suben al repo por tamaño; ver `.gitignore`) |
| 2 | **Netflix Top 10** (global y por país, semanal) | https://www.netflix.com/tudum/top10 (archivos "Download the data") | Qué se consume en la plataforma: horas vistas, semanas en el ranking y países donde entró cada título. Cobertura en el repo: 2021-07-04 a 2023-10-22 (4.840 filas globales; 225.760 filas por país, 94 países). | `data/netflix_top10_global.tsv`, `data/netflix_top10_countries.tsv` |
| 3 | **TMDB API** | https://developer.themoviedb.org/ | País de producción, idioma original, sinopsis y pósters. Se usa para verificar el país real de cada obra (IMDb solo da regiones de lanzamiento) y para la interfaz de la app. | `data/tmdb_titles_cache.json` (4.539 títulos en caché) y `verified_production_countries.parquet` |
| 4 | **Dumps abiertos TMDB-IMDb (HuggingFace)** | https://huggingface.co/datasets/HenryWaltson/TMDB-IMDB-Movies-Dataset y https://huggingface.co/datasets/ada-datadruids/full_tmdb_movies_dataset | Presupuestos y recaudación reportados en TMDB, ya cruzados con el `imdb_id`, y países de producción. | `empirical_movie_budgets.parquet`, `verified_production_countries.parquet` |
| 5 | **Wikidata (SPARQL)** | https://query.wikidata.org/sparql | Presupuesto de producción (propiedad P2130) con su moneda, unido por ID de IMDb (P345). Aporta 7.296 presupuestos. | `empirical_movie_budgets.parquet` |
| 6 | **MovieLens `ml-latest-small` (GroupLens)** | https://grouplens.org/datasets/movielens/latest/ | ~100.000 calificaciones de usuarios reales con timestamp, unidas a IMDb vía `links.csv`. Se usan para el filtrado colaborativo y para evaluar el recomendador. | `data/movielens/` (no se sube); resultados en `movielens_cf_embeddings.parquet`, `movielens_item_popularity.parquet` y `movielens_eval_sessions.parquet` (este último **no está en git**, ver notas) |
| 7 | **US BLS CPI-U** | https://www.bls.gov/cpi/ | Índice de precios para pasar presupuestos a USD constantes de 2024. | `data/macro_internet_population_reference.json` |
| 8 | **Banco Mundial / ITU: usuarios de internet** | https://data.worldbank.org/indicator/IT.NET.USER.ZS | Usuarios de internet por país (2023) para medir el sesgo de cobertura de IMDb (votos por usuario conectado). | `data/macro_internet_population_reference.json` |

Notas:
* Los `.tsv.gz` de IMDb y la carpeta de MovieLens no están en el repo. Para reconstruir todo desde cero hay que
  descargarlos en `data/` y correr `python main.py --all`. Con los parquets actuales se pueden re-ejecutar el
  recomendador, el modelo ML y los tests sin los crudos.
* MovieLens se descarga de https://files.grouplens.org/datasets/movielens/ml-latest-small.zip (978 KB; MD5
  `31a303aabbc519bd33d025e44d6c2570`) y se descomprime en `data/movielens/`. Con eso,
  `python src/rebuild_directors_countries_and_cf.py --cf-only` regenera solo las sesiones y los vectores CF, sin
  tocar IMDb; las sesiones salen idénticas en cada corrida.
* **`movielens_eval_sessions.parquet` salió del control de versiones** (`git rm --cached` y entrada en `.gitignore`): guarda
  el historial de calificaciones de cada usuario de MovieLens, y no corresponde subir datos a nivel de usuario. El archivo
  sigue en el disco local. Quien clone el repo debe descargar `ml-latest-small` y correr
  `python src/rebuild_directors_countries_and_cf.py --cf-only` para recrearlo. `movielens_cf_embeddings.parquet` (un vector
  por película, sin historiales de usuarios) sigue en git.
* **Cuánto de MovieLens se usa** (`output/reports/movielens_usage.json`): se usa todo `ml-latest-small` (100.836
  calificaciones, 610 usuarios, 9.724 películas calificadas), pero solo el **8,11 %** de las calificaciones (8.176, de 517
  usuarios) cae en el catálogo internacional sin EE. UU. (1.833 películas). **No se descargó `ml-latest` completo** por su
  tamaño; no está en el repo ni en este análisis.
* `requirements.txt` fija `scikit-learn==1.7.0`.
* `.env.example` muestra las variables para usar la API de TMDB en vivo; sin clave, la app usa la caché local.

## 2. Archivos procesados en `output/parquet/`

| Archivo | Filas | Qué contiene | Lo genera |
| :--- | ---: | :--- | :--- |
| `title_basics.parquet` | 1.130.064 | `title.basics` filtrado (películas y series, no adultas) con tipos chicos (`INT16`, `INT32`). | `src/stage1_ingestion.py` |
| `title_ratings.parquet` | 1.727.016 | `title.ratings` (rating y votos). | `src/stage1_ingestion.py` |
| `netflix_top10_aggregated.parquet` | 6.002 | Top 10 agregado por título: horas vistas, semanas, países alcanzados. | `src/stage1_ingestion.py` |
| `catalogo_internacional_master.parquet` | 132.887 | Tabla maestra 1 fila por `tconst` (>= 100 votos): rating bayesiano, regiones e idiomas de `title.akas`, país de origen verificado, Top 10. | `src/stage2_eda_cleaning.py` + `src/rebuild_directors_countries_and_cf.py` |
| `movie_cast.parquet` | 132.887 | Directores, guionistas y elenco principal (nombres e IDs `nconst`). | `src/stage2_eda_cleaning.py` + `src/rebuild_directors_countries_and_cf.py` |
| `series_episodes.parquet` | 1.002.770 | Episodios de series (temporada, número, duración), desde `title.episode`. Lo usa la app (ficha de series). | Generado en una versión anterior del pipeline (commit `b41fb9c`); hoy no hay script que lo regenere |
| `verified_production_countries.parquet` | 99.425 | País de producción verificado (dumps TMDB-IMDb y API TMDB). Corrige ~8.000 obras de Hollywood que `title.akas` asignaba a otros países por doblajes. | `src/fetch_empirical_budgets.py` |
| `empirical_movie_budgets.parquet` | 27.899 | Presupuestos y recaudación reales en USD 2024 (dumps TMDB 20.497, Wikidata 7.296, API 106). | `src/fetch_empirical_budgets.py` |
| `country_financials_and_bias.parquet` | 57 | Costo mediano por país, ROI de taquilla, factor de sesgo de cobertura IMDb y eficiencia **película contra película** (horas por película en el Top 10 / costo mediano), con sus `n` y la columna `muestra_valida_eficiencia`. La eficiencia solo se calcula con >= 10 películas en el Top 10 y >= 10 presupuestos: **13 de 57 países**; el resto queda vacío ("n/d" en la app). Reemplaza a la métrica anterior que mezclaba horas de series con el costo de películas (p. ej. "51,9 M h por USD 1 M" en Colombia, descartada). | `src/audit_budgets_and_bias.py` |
| `international_hubs_metrics.parquet` | 57 | Métricas por país (2015-2024): rating vs. benchmark, alcance, Top 10, horas y estrategia sugerida. | `src/stage4_hubs_decision.py` |
| `country_genre_specialization.parquet` | 96 | Matriz país x género (12 países x 8 géneros) con puntaje de especialización. | `src/localization_and_genre_analytics.py` |
| `ml_raw_anomalies_2015_2023.parquet` | 4.500 | Obras 2015-2023 con datos raros (p. ej. duraciones de 1 a 1.611 min) que se suman al corpus ML sin limpiar, para que el tratamiento de outliers ocurra dentro del pipeline y solo con Train. | Generado en la versión ML v10 (commit `d460f8b`); hoy solo se actualizan sus columnas de país y crew |
| `country_ml_greenlight_scores.parquet` | 38 | Ranking de países del modelo ML (predicción en Test vs. realidad). | `src/investment_ml_model.py` |
| `movielens_cf_embeddings.parquet` | 1.795 | Vectores de 64 dimensiones del filtrado colaborativo (SVD sobre ratings de MovieLens). | `src/rebuild_directors_countries_and_cf.py` |
| `movielens_item_popularity.parquet` | (una fila por película) | Baseline de popularidad de la clase: `n_raters` (usuarios distintos de MovieLens que calificaron cada película, sin los pares objetivo ocultos) y `mean_rating`. | `src/rebuild_directors_countries_and_cf.py` (lo lee `src/ml_popularity.py`) |
| `movielens_eval_sessions.parquet` | 440 | Sesiones leave-one-out (historial + objetivo oculto). Las primeras 250 válidas (160 usuarios) se usan para evaluar; el resto entrena LambdaMART. **No está en git**; se regenera con `--cf-only`. | `src/rebuild_directors_countries_and_cf.py` |

Archivos auxiliares fuera de `output/parquet/`:
* `data/ml_greenlight_simulator.pkl`: modelos campeones calibrados que usa el simulador de la app.
* `output/cache/*.pkl`: índices del recomendador y del grafo de actores para que la app arranque rápido (no se suben).
* `output/reports/*.json|md`: métricas y reportes que citan `HALLAZGOS_Y_DECISION.md` y la presentación. Nuevos:
  `movielens_usage.json` (uso de MovieLens) y `top10_homonyms_audit.md/.json` (auditoría de homónimos del Top 10).

## Nota sobre el cruce Top 10 - catálogo

El Top 10 de Netflix se une al catálogo por **nombre de título**, así que hay homónimos (p. ej. *Dahmer* de 2022 contra la
película de 2002). La auditoría (`output/reports/top10_homonyms_audit.md`) marca como mal asignadas con seguridad el
**0,79 %** de las horas en el alcance de la matriz de hubs (sin EE. UU., desde 2015), el **2,65 %** sin EE. UU. y el
**5,89 %** en todo el catálogo cruzado. Corea del Sur sigue #1 en horas (solo cambian Reino Unido y España entre el
segundo y el tercer puesto). La tabla maestra **no se reconstruyó** porque faltan los `.tsv.gz` crudos de IMDb; la
auditoría solo mide el error y la eficiencia por película excluye los casos seguros.

## 3. Cascada de filtros (cuántas filas quedan en cada paso)

Fuente: `output/reports/waterfall_population_report.md`.

| Paso | Filas | Comentario |
| :--- | ---: | :--- |
| `title.basics` (películas y series no adultas) | 1.130.064 | |
| Títulos con rating en `title.ratings` | 1.727.016 | Incluye episodios y otros tipos; se une por `tconst` |
| Catálogo maestro (join 1:1, filtro temporal y >= 100 votos) | 132.887 | 11,76 % de `title.basics` |
| Catálogo internacional (sin EE. UU.) | 83.836 | Se excluyen 49.051 producciones de EE. UU. |
| Catálogo de la app y del recomendador (>= 500 votos) | 39.608 | Películas y series internacionales |
| Corpus ML (2015-2023, internacional) | 35.967 | 70/15/15 = 25.176 / 5.395 / 5.396 |
| Títulos internacionales con presencia en Top 10 Netflix | 2.113 | |

Lo que se pierde con los filtros: el piso de 100 votos deja afuera la mayoría de las producciones pequeñas; por eso
el modelo ML usa ponderación por probabilidad de selección (IPSW) estimada sobre las 311.017 obras de
`title_basics` 2015-2023 (ver `HALLAZGOS_Y_DECISION.md`, limitaciones).
