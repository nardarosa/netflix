# Cambios y explicación del proyecto

Registro de auditoría y guía de estudio de todo lo que se hizo en esta etapa del trabajo final. Todos los números
salen de `output/reports/` (versión actual en disco) y, para el "antes", de la versión del último commit
(`a6a2ae6`). Nada de esto está commiteado todavía.

> **Aviso.** Este archivo conserva la historia de la primera ronda (secciones 1 a 6). La **sección 7** documenta la
> segunda ronda y corrige varias cifras de la primera: lo marcado "(primera ronda, descartado)" ya no vale.

---

## 1. Resumen ejecutivo

**Problema inicial.** El proyecto funcionaba, pero tenía tres tipos de problemas:

1. **Métricas que no se podían defender.** La comparación del recomendador contra "lo más popular" era injusta
   (los objetivos de evaluación tenían < 350.000 votos y la popularidad recomendaba justo los títulos con más
   votos). El modelo de ML usaba una variable con fuga (`has_distinct_orig_title`) y un Classifier Chain que no
   mejoraba nada. El split de datos cambiaba entre corridas, así que las métricas también.
2. **Lenguaje exagerado.** La documentación hablaba de "efecto causal puro", "Heckman Etapa-0", "Fréchet" y
   "0 % fuga", cosas que el análisis no demuestra.
3. **Documentación dispersa.** Tres documentos largos y superpuestos, sin uno que respondiera la pregunta de negocio.

**Qué se logró.**

* El recomendador se evalúa en dos escenarios (catálogo completo y nicho < 350k votos), con 250 sesiones de
  160 usuarios distintos e intervalos de confianza por bootstrap.
* El ML quedó sin la variable con fuga y sin Classifier Chain, con una comparación clara Regresión Logística
  (baseline) vs. LightGBM (campeón), y con un split determinístico.
* Se agregó medición de memoria con `tracemalloc`, textos dinámicos en las tendencias históricas y `.env.example`.
* La documentación quedó en dos archivos: `DATOS.md` (fuentes) y `HALLAZGOS_Y_DECISION.md` (decisión de negocio).
* Se descargó MovieLens `ml-latest-small` y se regeneraron las sesiones de evaluación.

**Estado final.**

* **Tests:** `python -m unittest discover -s tests -v` → **11/11 OK**.
* **Determinismo del recomendador:** las sesiones regeneradas desde MovieLens salieron **idénticas** a las que ya
  estaban (440 filas, mismos objetivos). Se forzó la reconstrucción de la caché dos veces y las dos corridas dieron
  **exactamente** el mismo JSON.
* **Determinismo del ML:** dos cargas del corpus dan el mismo hash (35.967 filas); re-entrenar dio las mismas
  métricas.
* **Resultado del recomendador (primera ronda, descartado; ver sección 7):** se había comparado contra la popularidad por
  votos de IMDb (6,4 %) y se decía "2,25 veces". Con la popularidad de la clase (usuarios de MovieLens) el híbrido
  **empata** en el nicho (14,4 % vs. 15,2 %).
* **Ranking de países:** Corea del Sur #1 (puntaje 76,4), Spearman 0,693 (probabilidad predicha vs. realidad de test; el
  puntaje final vs. realidad es 0,614, ver sección 7).

---

## 2. Qué se cambió, archivo por archivo

### Nota sobre los tamaños de los diffs (para no asustarse en GitHub Desktop)

`git diff HEAD --stat` muestra **37 archivos, +4.141 / −4.693 líneas**. `git diff HEAD -w --stat`, que ignora
cambios de espacios, muestra casi lo mismo (+4.132 / −4.684). O sea: **no hay cambios masivos por saltos de línea.**

* `src/investment_ml_model.py` tiene un diff real de **309 líneas** (+138 / −171), con y sin `-w`. Git avisa
  `LF will be replaced by CRLF the next time Git touches it` en algunos archivos: es solo un aviso de cómo Windows
  va a guardar los fines de línea, no un cambio de contenido.
* El diff más grande es `output/reports/investment_ml_metrics.json` (**~6.100 líneas**). No es "mucho cambio de
  lógica": ese JSON guarda las curvas ROC/PR punto por punto, y al re-entrenar cambian miles de números
  decimales.
* Las imágenes (`.png`), el `.pkl` y los `.parquet` son binarios: GitHub Desktop solo muestra que cambiaron.

### Tabla completa de archivos

| Archivo | Estado | Qué cambió en concreto | Por qué se hizo | Cómo se hizo |
| :--- | :---: | :--- | :--- | :--- |
| `src/evaluate_recommender.py` | Modificado | Reescrito. Reporta dos escenarios (`catalogo_completo` y `pool_nicho_menos_350k`), cuenta usuarios distintos y usuarios compartidos con LambdaMART, agrega bootstrap pareado (5.000 remuestreos) y genera el `.md` en español. Mantiene la clave `models` (= catálogo completo) por compatibilidad. | El filtro `< 350k` sesgaba la comparación contra popularidad; había que mostrar las dos métricas por separado. | Reescritura del script; constantes `NICHE_MAX_VOTES = 350_000` y `EVAL_SESSIONS = 250`. |
| `src/rebuild_directors_countries_and_cf.py` | Modificado | `build_movielens_collaborative_filtering(target_max_votes=350_000)` con parámetro explícito y docstring; nueva opción `--cf-only`. | Hacer visible el filtro `< 350k` en lugar de esconderlo en un comentario, y poder regenerar solo MovieLens sin tocar IMDb. | Edición del código y un nuevo bloque en `__main__`. |
| `src/investment_ml_model.py` | Modificado | Sin `has_distinct_orig_title` ni `originalTitle` en el texto del pitch; sin Classifier Chain; elección del campeón por PR-AUC promedio en CV de 5 folds; nuevos bloques `baseline_vs_champion` y `joint_probability`; orden por `tconst` para que el split sea reproducible; versión del simulador "v15"; comentarios en lenguaje llano. | Fuga de datos, complejidad sin ganancia y métricas que cambiaban entre corridas. | Edición del código y re-entrenamiento completo (dos veces; la segunda, para refrescar el bloque del recomendador). |
| `src/stage1_ingestion.py` | Modificado | Funciones `measure_memory` (`tracemalloc`), `process_peak_memory_mb` (pico de todo el proceso), `profile_memory_on_existing_parquets` y opción `--profile-only`. Si faltan los `.tsv.gz`, solo perfila. | Requisito de los apuntes: medir memoria y mostrar el efecto de los tipos chicos, sin pisar parquets. | Edición; se corrió `python src/stage1_ingestion.py --profile-only`. |
| `src/stage3_history_trends.py` | Modificado | Los hallazgos del reporte se calculan desde la tabla, en lugar de estar escritos a mano; eras en orden cronológico; advertencia de cautela. | Los textos fijos no coincidían con los datos. | Edición y re-ejecución. |
| `src/causal_and_genre_analytics.py` → `src/localization_and_genre_analytics.py` | Renombrado y modificado | Función `run_localization_and_genre_analytics`; clave JSON `localization_association` con interpretación "no es un efecto causal". | Decir "asociación ajustada", no "efecto causal puro". | `git mv` + edición + re-ejecución. |
| `main.py` | Modificado | Import y llamada al módulo renombrado; mensajes en lenguaje llano. | Consistencia con el renombre. | Edición. |
| `src/business_service.py` | Modificado | Lee `localization_and_genre_matrix.json`; el payload de la API usa la clave `localization_association`. | Consistencia con el renombre. | Edición. |
| `src/stage5_recommender.py` | Modificado | Docstrings sin "0 % fuga" ni números viejos. | Bajar jerga. | Edición. |
| `src/swd_ml_figures.py` | Modificado | Títulos y pies de figura en lenguaje llano. | Bajar jerga. | Edición; las figuras se regeneran con el ML. |
| `web/index.html` | Modificado | Sección "Depuración y Asociaciones", caja `localization-assoc-box`; números fijos del benchmark reemplazados por "Cargando…". | Bajar jerga y que la app lea los números del JSON. | Edición. |
| `web/js/app.js` | Modificado | `renderLocalizationBox`; la caja de benchmark usa el escenario de nicho y muestra sesiones y usuarios. | Mostrar la comparación justa. | Edición. |
| `web/js/ui_helpers.js` | Modificado | Simulador: probabilidad conjunta en lugar del bloque del Classifier Chain; sin menciones a Fréchet. | Coherencia con el modelo nuevo. | Edición. |
| `tests/test_netflix_system.py` | Modificado | Test 04: 250 sesiones, más de 100 usuarios, 0 compartidos, el híbrido le gana a todos en el nicho y el IC excluye el cero. Test 08: nombres nuevos (asociación). Test 11: `joint_probability` y `baseline_vs_champion`, umbrales nuevos. Siguen siendo 11 tests. | Los umbrales viejos estaban calibrados al modelo con fuga. | Edición. Ver la sección 5. |
| `.env.example` | Modificado | `TMDB_API_KEY=` y `TMDB_READ_ACCESS_TOKEN=` vacíos, `SERVER_HOST` y `SERVER_PORT`. | Requisito: mostrar qué variables hacen falta sin subir claves. | Reescritura. |
| `README.md` | Modificado | Más corto, sin números propios, enlaza a `HALLAZGOS_Y_DECISION.md` y `DATOS.md`; comandos, incluida `--cf-only`. | Unificar la documentación. | Reescritura. |
| `DATOS.md` | Creado | 8 fuentes con URL, qué aporta cada una, 15 parquets con filas y script generador, cascada de filtros y cómo bajar MovieLens (con su MD5). | Entregable "bases de datos usadas". | Archivo nuevo. |
| `HALLAZGOS_Y_DECISION.md` | Creado | Documento ejecutivo: respuesta corta, datos, 3 tendencias con recomendación, dónde invertir (hubs + ML), propuesta de contenido, recomendador, app y limitaciones. | Entregable "documento de hallazgos". | Archivo nuevo, con los números de los JSON. |
| `DOCUMENTACION_SISTEMA_NETFLIX.md` | Eliminado | — | Superpuesto con los documentos nuevos y con jerga a eliminar. | `git rm`. |
| `MODELOS_IA_Y_METRICAS_DETALLADAS.md` | Eliminado | — | Ídem. | `git rm`. |
| `DOCUMENTACION_EDA_EXHAUSTIVO.md` | Eliminado | — | Ídem. | `git rm`. |
| `output/reports/causal_econometrics_report.md` | Eliminado | Reemplazado por `localization_association_report.md`. | Nombre y lenguaje "causal". | `git rm`; lo genera el módulo renombrado. |
| `output/reports/causal_dubbing_and_genre_matrix.json` | Eliminado | Reemplazado por `localization_and_genre_matrix.json`. | Ídem. | `git rm`. |
| `output/reports/localization_association_report.md` | Creado | Asociación ajustada: +12,25 regiones, IC [11,74; 12,76], 2,08x. | Reemplazo del reporte "causal". | Generado por `localization_and_genre_analytics.py`. |
| `output/reports/localization_and_genre_matrix.json` | Creado | Mismos datos en JSON + matriz país × género + sensibilidad 2021-2024. | Lo lee la app. | Ídem. |
| `output/reports/recommender_metrics.json` | Modificado | Dos escenarios, bootstrap, usuarios distintos. | Ver arriba. | `python src/evaluate_recommender.py`. |
| `output/reports/recommender_evaluation.md` | Modificado | Tablas en español de los dos escenarios. | Ídem. | Ídem. |
| `output/reports/investment_ml_metrics.json` | Modificado | Métricas del ML nuevo. | Ídem. | `python src/investment_ml_model.py`. |
| `output/reports/mem_profile_report.json` | Modificado | Bloque nuevo `memory_profile_existing_parquets` (se conserva el bloque viejo de ingesta). | Medición de memoria. | `--profile-only`. |
| `output/reports/historical_trends_report.md` | Modificado | Textos calculados desde la tabla. | Ver arriba. | `python src/stage3_history_trends.py`. |
| `output/parquet/movielens_eval_sessions.parquet` | Modificado (binario) | Contenido idéntico (mismas 440 filas); solo cambian bytes de metadatos. | Se regeneró desde MovieLens. | `--cf-only`. |
| `output/parquet/movielens_cf_embeddings.parquet` | Modificado (binario) | 1.795 × 64; diferencia máxima 4,5e-7 (ruido numérico). | Ídem. | Ídem. |
| `output/parquet/country_ml_greenlight_scores.parquet` | Modificado (binario) | Ranking de países del ML nuevo. | Derivado del ML. | Re-entrenamiento ML. |
| `output/parquet/country_genre_specialization.parquet` | Modificado (binario) | Matriz país × género. | Derivado. | Módulo de localización. |
| `data/ml_greenlight_simulator.pkl` | Modificado (binario) | Modelo del simulador v15 (4,09 MB → 3,18 MB, sin objetos del chain). | Lo usa la app. | Re-entrenamiento ML. |
| `output/figures/4_…png` a `9_…png` | Modificados (binarios) | Figuras de outliers, comparación de modelos, curvas ROC/PR, matrices de confusión, contraste de países y **Figura 9** (curva PR del recomendador). | Reflejan el modelo y el recomendador nuevos. | Generadas por `investment_ml_model.py`. |
| `data/movielens/ml-latest-small/` | Agregado (ignorado por git) | `ratings.csv`, `links.csv`, `movies.csv`, `tags.csv`, `README.txt`. | Poder regenerar sesiones y CF. | Descarga verificada por MD5. |

**Parquets base que NO se tocaron:** `title_basics`, `title_ratings`, `catalogo_internacional_master`,
`movie_cast`, `international_hubs_metrics`, `empirical_movie_budgets`, etc. No estaban los `.tsv.gz` crudos de IMDb,
así que se trabajó sobre los parquets existentes, como pedía la regla.

### Métricas antes vs. después

"Antes" = versión commiteada en `a6a2ae6`. "Después" = archivos actuales.

> **Primera ronda.** En estas tablas "popularidad" es la popularidad por votos de IMDb. Con la definición de la clase (usuarios de MovieLens) los resultados cambian: ver sección 7.

**Recomendador (`recommender_metrics.json`)**

| Indicador | Antes | Después |
| :--- | :---: | :---: |
| Escenarios reportados | 1 (catálogo completo) | 2 (catálogo completo + nicho < 350k) |
| Sesiones / usuarios distintos | 250 / no se informaba | 250 / **160** (0 compartidos con LambdaMART) |
| Recall@10 híbrido, catálogo completo | 12,8 % | **13,6 %** (34/250) |
| Recall@10 popularidad, catálogo completo | 0,8 % | 0,8 % |
| Recall@10 contenido + grafo, catálogo completo | 6,8 % | 6,8 % |
| Recall@10 solo géneros | 3,2 % | 3,2 % |
| NDCG@10 híbrido, catálogo completo | 0,0782 | 0,0771 |
| Recall@10 híbrido, **nicho** | — | **14,4 %** (36/250) |
| Recall@10 popularidad, **nicho** | — | **6,4 %** (16/250) |
| Recall@10 contenido + grafo, nicho | — | 7,2 % |
| NDCG@10 híbrido vs. popularidad, nicho | — | 0,080 vs. 0,032 |
| Híbrido − popularidad, nicho (IC 95 %) | — | **+8,0 p.p. [+2,8; +13,2]** |
| Híbrido − contenido + grafo, nicho (IC 95 %) | — | +7,2 p.p. [+3,6; +11,2] |
| Híbrido − popularidad, catálogo completo | — | +12,8 p.p. [+8,4; +17,2] (comparación injusta, no se usa) |
| Cobertura de catálogo del híbrido (nicho) | — | 34,97 % (popularidad 0,8 %) |

**Bloque del recomendador dentro del reporte ML (Figura 9)**

| Indicador (híbrido) | Antes (commit) | Después |
| :--- | :---: | :---: |
| MAP (área bajo la curva PR por usuario) | 0,0733 | **0,0687** |
| Recall@50 | 29,6 % | 28,8 % |
| Recall@100 | 33,6 % | 33,6 % |

Dentro de esta misma sesión hubo un valor intermedio de MAP, 0,0704, calculado con la caché vieja del
recomendador. Ya no vale: el definitivo es **0,0687**.

**Machine learning (`investment_ml_metrics.json`)**

| Indicador | Antes | Después |
| :--- | :---: | :---: |
| Campeón M1 / M2 | LightGBM / LightGBM | LightGBM / LightGBM |
| Regla para elegir campeón | mejor en un solo split de validación | **mayor PR-AUC promedio en CV de 5 folds** |
| `has_distinct_orig_title` | incluida | **eliminada** |
| Probabilidad conjunta | Classifier Chain + límites de Fréchet | producto P1 × P2 calibradas |
| M1 PR-AUC test | 0,428 | 0,439 |
| M1 Brier test | 0,1115 | 0,1098 |
| M2 PR-AUC test | 0,715 | 0,712 |
| M2 Brier test | 0,1657 | 0,1668 |
| PR-AUC conjunta test | — | 0,449 (prevalencia 11,6 %) |
| Spearman ranking de países vs. realidad | 0,675 | **0,693** |
| Spearman top 30 | 0,612 | 0,632 |
| Corea del Sur (#1) | 82,96 | **76,4** |
| Top 5 de países | KR, JP, IN, GB, TR | KR, JP, IN, GB, TR (mismo orden) |
| Presupuestos reales en Train | 1.852 | 1.906 |

**Importante:** el "antes" y el "después" del ML **no son comparables uno a uno**. El split anterior dependía del
orden en que DuckDB devolvía las filas, que podía cambiar entre corridas. Ahora el split es fijo. Por eso la
PR-AUC de M1 subió un poco aunque se quitó una variable: no es que el modelo "mejoró al sacar la fuga", es que se
evalúa sobre otra partición. Lo que sí es comparable dentro de la versión nueva es la comparación LR vs. LightGBM.

**LR vs. LightGBM (versión nueva, test)**

| Métrica | M1 LR | M1 LightGBM | M2 LR | M2 LightGBM |
| :--- | :---: | :---: | :---: | :---: |
| PR-AUC CV 5 folds | 0,404 ± 0,014 | **0,426 ± 0,011** | 0,703 ± 0,005 | **0,714 ± 0,002** |
| PR-AUC test | **0,441** | 0,439 | 0,711 | **0,712** |
| ROC-AUC test | 0,777 | **0,787** | 0,793 | **0,803** |
| Brier test | 0,112 | **0,110** | 0,170 | **0,167** |
| Log-loss test | 0,366 | **0,362** | 0,512 | **0,505** |

**Tendencias históricas (`historical_trends_report.md`)**

| Indicador (no anglo, era SVOD 2017-2024) | Reporte commiteado | Reporte actual |
| :--- | :---: | :---: |
| Mediana de regiones | 13 | **11** |
| Títulos con >= 5 regiones | 85,17 % | **82,67 %** |
| Títulos en Top 10 / horas | 2.350 / 54.470 M | **1.547 / 27.016,6 M** |

El reporte commiteado no coincidía con los parquets actuales; probablemente se generó antes de la depuración de
países de origen del commit `a6a2ae6`. El actual se calcula desde la tabla, así que siempre coincide con los datos.

**Memoria (`mem_profile_report.json`, bloque nuevo)**

| Carga | DataFrame | Pico Python (`tracemalloc`) |
| :--- | :---: | :---: |
| `title_basics`, todas las columnas, tipos por defecto (1.130.064 filas) | 282,45 MB | 207,09 MB |
| `title_basics`, 4 columnas, 2015-2023, `category`/`int16` (311.017 filas) | **3,1 MB** | 52,0 MB |
| `title_ratings`, todo, `float64`/`int64` (1.727.016 filas) | 122,39 MB | 135,58 MB |
| `title_ratings`, `numVotes >= 100`, `float32` (434.953 filas) | **27,48 MB** | 40,77 MB |
| Pico de todo el proceso (incluye DuckDB y Arrow) | 997 MB | — |

**Asociación localización-alcance (sin cambios en los números, solo en el nombre y la interpretación):**
+12,25 regiones ajustadas (cruda +15,11), IC 95 % [11,74; 12,76], 2,08x, 8.257 títulos localizados vs. 28.940
controles. Spearman de la ventana 2021-2024 contra 2015-2024: 0,934.

---

## 3. Qué se sumó y qué se eliminó

### Lo que se sumó

* **MovieLens `ml-latest-small`** (GroupLens, Universidad de Minnesota). Zip de 978 KB, MD5
  `31a303aabbc519bd33d025e44d6c2570`, verificado contra el MD5 publicado. Quedó en
  `data/movielens/ml-latest-small/`; esa carpeta está en `.gitignore`, así que **no se sube al repo**. Windows no
  confiaba en la autoridad raíz del certificado del sitio, así que la descarga se verificó con el almacén de
  certificados de OpenSSL (no se desactivó la verificación).
* **Opción `--cf-only`** en `src/rebuild_directors_countries_and_cf.py`: regenera solo
  `movielens_eval_sessions.parquet` y `movielens_cf_embeddings.parquet`, sin tocar IMDb ni el maestro.
* **Medición con `tracemalloc`** en `src/stage1_ingestion.py` (opción `--profile-only`): escribe el bloque
  `memory_profile_existing_parquets` en `mem_profile_report.json` sin reescribir ningún parquet.
* **`.env.example`:** plantilla con `TMDB_API_KEY=` y `TMDB_READ_ACCESS_TOKEN=` vacíos. Sin clave, la app usa la
  caché local de TMDB.
* **`DATOS.md`** y **`HALLAZGOS_Y_DECISION.md`** (ver tabla).
* **Bloques nuevos en los JSON:** `scenarios`, `paired_bootstrap_*`, `n_distinct_users` (recomendador);
  `baseline_vs_champion`, `joint_probability` (ML); `localization_association` (asociación).

### Lo que se eliminó

* Los 3 `.md` viejos de documentación y los 2 reportes "causales" (ver tabla). No hay copia aparte: **siguen en el
  historial de git** (commit `a6a2ae6`) y se recuperan con `git show a6a2ae6:NOMBRE_DEL_ARCHIVO`.
* Del código del ML: la variable `has_distinct_orig_title`, el Classifier Chain (stacking, calibrador propio),
  los límites de Fréchet y la clave `classifier_chain_active`.

### Respaldos

Estas carpetas están fuera del repo (scratchpad de la sesión) y pueden borrarse al reiniciar la computadora:

* Parquets de MovieLens anteriores a la regeneración:
  `C:\Users\narda\AppData\Local\Temp\claude\s\442711423305\scratchpad\backup_parquet\`
* JSON del recomendador y del ML antes de cada corrida:
  `C:\Users\narda\AppData\Local\Temp\claude\s\442711423305\scratchpad\`
  (`recommender_metrics_PRE_ML.json`, `ml_before_cf.json`, `ml_HEAD.json`, `rec_HEAD.json`)

Todo lo commiteado se puede recuperar igual con git.

---

## 4. Cómo se ejecutó el proceso (paso a paso reproducible)

Desde la raíz del repo `netflix`:

1. **Perfil de memoria** (no toca parquets):
   ```powershell
   python src/stage1_ingestion.py --profile-only
   ```
2. **Tendencias históricas y asociación de localización** (reescriben solo reportes y un parquet derivado):
   ```powershell
   python src/stage3_history_trends.py
   ```
   ```powershell
   python src/localization_and_genre_analytics.py
   ```
3. **Descargar MovieLens** desde https://files.grouplens.org/datasets/movielens/ml-latest-small.zip, verificar
   el MD5 `31a303aabbc519bd33d025e44d6c2570` y descomprimir en `data/movielens/` (debe quedar
   `data/movielens/ml-latest-small/ratings.csv`).
4. **Regenerar sesiones y vectores del filtrado colaborativo:**
   ```powershell
   python src/rebuild_directors_countries_and_cf.py --cf-only
   ```
   Resultado: 1.795 películas con vectores de 64 dimensiones y 440 sesiones.
5. **Evaluar el recomendador** (la caché del recomendador se reconstruye sola porque cambió el parquet de CF):
   ```powershell
   python src/evaluate_recommender.py
   ```
6. **Re-entrenar el ML** (~8 minutos):
   ```powershell
   python src/investment_ml_model.py
   ```
7. **Tests:**
   ```powershell
   python -m unittest discover -s tests -v
   ```

**Por qué se volvió a correr el ML al final.** El ML ya estaba re-entrenado, pero su reporte incluye un bloque
calculado con el recomendador (`user_recommender_pr_auc_movielens`: MAP y Recall@50/100) y la **Figura 9**
(`9_curva_pr_auc_recomendador_usuarios.png`). Ese bloque se había calculado con la caché vieja. Al regenerar el CF,
la caché se reconstruyó y había que recalcularlo. Resultado: **todas** las métricas del ML quedaron idénticas, y solo
cambió ese bloque (MAP 0,0704 → **0,0687**).

**Por qué cambió el 13,6 % del nicho a 14,4 %.** Al reconstruirse la caché, LambdaMART se reentrenó con el código
actual. La caché anterior se había armado con una versión vieja. Se forzó la reconstrucción dos veces y las dos
corridas dieron el mismo JSON, así que **14,4 % es el valor estable**.

---

## 5. Por qué se tomó cada decisión

| Decisión | De dónde viene | Explicación |
| :--- | :--- | :--- |
| Reportar nicho y catálogo completo por separado | Problema técnico + pptx ("demostrar que recomienda mejor que lo más popular") | Los objetivos ocultos se eligieron con < 350k votos. En catálogo completo la popularidad recomienda los 26 títulos con >= 350k votos, que nunca son el objetivo: sale 0,8 % por construcción. Ese "16 veces mejor" es injusto. En el nicho, los 4 modelos eligen entre los mismos 1.750 títulos: ahí la diferencia (2,25 veces) sí se podía defender. **(Primera ronda, descartado: era contra la popularidad por votos de IMDb; ver sección 7.)** |
| Aclarar "250 sesiones de 160 usuarios" | Transparencia | El 154 que se esperaba salía de las primeras 250 filas crudas, no de las 250 sesiones válidas que se evalúan. |
| Bootstrap pareado | Rigor | Con 250 sesiones el resultado tiene ruido. El IC dice si la mejora podría ser casualidad: [+2,8; +13,2] no incluye el cero. |
| Quitar `has_distinct_orig_title` | Fuga de datos | Indica si el título tiene otro nombre en otro idioma. Eso se registra **después** de distribuir la obra: le da al modelo información del futuro. |
| Quitar el Classifier Chain | Complejidad sin ganancia | La versión anterior medía en validación: chain PR-AUC conjunta 0,414 vs. producto simple 0,429. Era peor y más difícil de explicar. Se reemplazó por P1 × P2 calibradas. |
| Elegir campeón por CV de 5 folds | Estabilidad | Con un solo split, la LR "ganaba" M1 por 0,003: ruido. El promedio de 5 folds es una medida más estable. |
| Split determinístico (orden por `tconst`) | Reproducibilidad | Si el split cambia entre corridas, cualquiera que corra el código obtiene otros números. |
| Umbrales nuevos en el test 11 | Coherencia | Los viejos (M1 PR-AUC > 0,41 y > 2,5 veces la prevalencia; M2 > 0,70; Spearman >= 0,65) estaban ajustados al modelo con fuga. Los nuevos tienen fundamento: PR-AUC > 2 veces (M1) y > 1,8 veces (M2) la prevalencia, Brier mejor que un predictor constante p(1−p) y Spearman >= 0,5. |
| `tracemalloc` + `--profile-only` | `Entrevista para Netflix.md` (medir memoria, tipos chicos, pico) | Muestra con números que elegir columnas y tipos chicos baja `title_basics` de 282 MB a 3,1 MB. |
| Textos dinámicos en tendencias | Problema técnico | El texto decía "13 regiones" y la tabla actual da 11. Ahora el texto se calcula desde la tabla. |
| `.env.example` | Buena práctica | Muestra qué claves hacen falta sin subir secretos. |
| "Asociación ajustada por covariables pre-estreno" en lugar de "efecto causal puro" | Honestidad | El emparejamiento solo controla lo observado. Idiomas y regiones salen de la misma fuente (`title.akas`) y puede haber confusores (marketing, acuerdos de distribución). |
| "Ponderación por probabilidad de selección (IPSW)" en lugar de "Heckman Etapa-0" | Precisión | Lo que el código hace es IPSW, no un modelo de Heckman. |
| Eliminar "Fréchet" y "0 % fuga" | Honestidad | Fréchet pertenecía al chain eliminado. "0 % fuga" es una afirmación que nadie puede garantizar; se reemplazó por describir qué se hizo para evitarla. |
| Unificar documentación | pptx (entregables) | La pptx pide "bases de datos usadas" y "documento de hallazgos". Tres documentos largos superpuestos se reemplazaron por `DATOS.md` + `HALLAZGOS_Y_DECISION.md`. |

---

## 6. Qué es cada cosa (glosario práctico)

**MovieLens `ml-latest-small`.** Dataset público de GroupLens con ~100.000 calificaciones (100.836) de usuarios
reales a películas, con fecha. Lo usamos porque Netflix no publica datos de usuarios. *Para defenderlo:* "Es la única
señal pública de comportamiento individual con historial; la unimos a IMDb con `links.csv`."

**Sesiones de evaluación (`movielens_eval_sessions.parquet`).** 440 filas: para cada usuario, su historial y un título
oculto que calificó bien después. Las primeras 250 válidas se usan para evaluar y el resto entrena LambdaMART con
otros usuarios. *Defensa:* "Simulamos la situación real: con lo que viste antes, ¿adivinamos lo siguiente que te
gustó?"

**Vectores CF (`movielens_cf_embeddings.parquet`).** 1.795 películas × 64 números que resumen "a qué tipo de usuario
le gusta". Se obtienen factorizando la matriz usuario × película. *Defensa:* "Capturan gustos compartidos que los
metadatos no ven."

**`--cf-only`.** Opción que regenera solo esas dos tablas desde MovieLens. *Defensa:* "Podemos reproducir la
evaluación sin tener los dumps de IMDb, y verificamos que sale idéntica."

**`tracemalloc`.** Módulo de Python que mide cuánta memoria asigna Python. No ve la memoria de librerías en C++
(DuckDB, Arrow); por eso también medimos el pico del proceso. *Defensa:* "Medimos en vez de suponer: con tipos chicos
`title_basics` pasa de 282 MB a 3,1 MB."

**Parquet y DuckDB.** Parquet guarda los datos por columna y comprimidos: se leen solo las columnas necesarias.
DuckDB es una base analítica que corre dentro de Python y consulta Parquet o CSV con SQL sin cargarlos enteros en
memoria. *Defensa:* "Es como tener un motor SQL rápido en la notebook, sin servidor."

**Fuga de datos (data leakage).** Cuando el modelo usa información que no estaría disponible en el momento de
decidir (por ejemplo, datos posteriores al estreno). Infla las métricas y el modelo falla en la vida real.
*Defensa:* "Solo usamos variables que un productor conoce antes de aprobar el proyecto."

**`has_distinct_orig_title`.** Variable que valía 1 si el título tiene otro nombre en otro idioma. Era fuga porque
ese nombre aparece cuando la obra ya se distribuyó afuera. *Defensa:* "La sacamos aunque ayudaba a la métrica,
porque era trampa."

**Classifier Chain.** Técnica que encadena clasificadores: la salida del primero entra como variable al segundo.
Se usaba para la probabilidad de "éxito **e** internacional". *Defensa:* "Medimos que era peor que multiplicar las dos
probabilidades (0,414 vs. 0,429) y lo sacamos."

**Regresión Logística vs. LightGBM.** La logística es un modelo lineal, simple e interpretable: nuestro piso.
LightGBM suma cientos de árboles pequeños, cada uno corrigiendo al anterior, y capta interacciones (por ejemplo,
duración × formato). *Defensa:* "LightGBM fue mejor en validación cruzada y está mejor calibrado, pero la ventaja es
chica; en PR-AUC de test del modelo de éxito empatan."

**Calibración y Brier.** Un modelo está calibrado si, cuando dice 30 %, pasa más o menos 3 de cada 10 veces. El
Brier es el error cuadrático medio entre la probabilidad y lo que pasó (0 = perfecto); menor es mejor. *Defensa:* "El
negocio usa la probabilidad para decidir presupuesto; por eso nos importa que sea creíble, no solo que ordene bien."

**PR-AUC.** Área bajo la curva precisión-recall. Con clases desbalanceadas (16 % de éxitos) es más exigente que
ROC-AUC. Un modelo al azar saca una PR-AUC igual a la prevalencia. *Defensa:* "Nuestro modelo de éxito saca 2,8
veces lo que sacaría el azar."

**Spearman.** Correlación entre dos rankings (de −1 a 1). *Defensa:* "El ranking de países que predice el modelo
se parece al que realmente pasó en test: 0,693 (probabilidad predicha); el puntaje final da 0,614."

**MAP.** Promedio, entre usuarios, de la precisión en cada posición donde aparece el acierto. Resume toda la curva
precisión-recall del recomendador, no solo el top 10. *Defensa (segunda ronda):* "El híbrido saca 0,0687, contra 0,0265
de la popularidad de MovieLens (Figura 9); la de votos de IMDb (0,0104) queda solo como referencia."

**IC (intervalo de confianza).** Rango donde probablemente está el valor real. Lo calculamos con bootstrap pareado:
remuestreamos las 250 sesiones 5.000 veces y miramos la diferencia en cada remuestreo. *Defensa:* "La mejora sobre
popularidad por votos de IMDb (primera ronda, referencia) está entre +2,8 y +13,2 puntos con 95 % de confianza. Contra
la popularidad de MovieLens: en el nicho, de −6,8 a +5,2 (incluye el cero: empate); en catálogo completo, de +3,2 a +13,6,
pero esa comparación lo favorece: las películas ocultas nunca son de las más votadas. Por eso tomamos como válida la
de nicho, y la ventaja que defendemos es la cobertura (35 % vs. 0,8 %)."

**Asociación ajustada por covariables pre-estreno vs. causalidad.** Comparamos títulos parecidos en todo lo que se
sabe antes del estreno (país, género, lustro, formato, duración, reputación del director), con y sin localización
en 4 o más idiomas. Eso elimina diferencias **observadas**, pero no prueba causa: puede haber cosas no medidas, y
un éxito puede atraer más doblajes. *Defensa:* "Decimos que la localización va de la mano de más alcance, no que lo
cause."

**IPSW (ponderación por probabilidad de selección).** Solo vemos títulos con >= 100 votos (8,39 % de 311.017).
Estimamos la probabilidad de que cada título "sobreviva" a ese filtro y ponderamos por la inversa: los tipos de
título poco representados pesan más. *Defensa:* "Corrige parte del sesgo de supervivencia con lo que sí podemos
observar."

**TF-IDF.** Representa cada título por sus palabras (géneros, país, actores, sinopsis), dando más peso a las
palabras raras. **SVD / LSA:** comprime esa representación a 96 dimensiones que agrupan conceptos parecidos (LSA es
SVD aplicada a texto). **LambdaMART:** modelo de árboles que aprende a ordenar listas optimizando directamente la
calidad del ranking (NDCG). **MMR:** al armar la lista final, va eligiendo títulos relevantes pero distintos de los
ya elegidos, para que no sean 10 iguales. *Defensa:* "Primero buscamos candidatos parecidos, después un modelo
aprendido decide el orden y al final diversificamos."

**Determinismo y caché.** Determinístico = misma entrada, mismo resultado. La caché del recomendador
(`output/cache/`) guarda modelos ya calculados para que la app arranque rápido; se invalida sola cuando cambia un
parquet del que depende. *Defensa:* "Verificamos que regenerar todo desde MovieLens da exactamente los mismos
números en dos corridas."

---

## 7. Segunda ronda: auditoría técnica y correcciones

Esta sección agrega los cambios de la segunda ronda. Las secciones 1 a 6 conservan la historia de la primera ronda;
**todo lo que ahí figure como "popularidad 6,4 %", "2,25 veces" o "Spearman 0,693 del ranking" quedó superado por esta
sección** y está marcado así donde aparece. Los números salen de `RESUMEN_NUMEROS_VERIFICADOS.md` y de
`output/reports/`. Nada está commiteado. Tests: **12/12 OK** (ver la fila "Tests" de 7.3).

### 7.1 Por qué se hizo y qué se encontró

1. **La definición de popularidad era otra.** En la primera ronda "popularidad" era el ranking por votos de IMDb. La
   definición de la clase es otra: cuántos usuarios de MovieLens calificaron cada película. Con esa definición, en el
   segmento de nicho el híbrido **no gana** (empata) y el "2,25 veces" **se elimina**. La popularidad por votos de IMDb
   (6,4 %) queda solo como referencia histórica.
2. **Faltaba la era DVD en la tabla de `HALLAZGOS_Y_DECISION.md`, no en el código.** `config.py` ya tenía `DVD_Era
   (1997-2009)` y `historical_trends_report.md` ya la mostraba (12.780 títulos anglo y 17.439 no anglo). La tabla que
   escribimos a mano saltaba de VHS a streaming temprano. Se agregó la fila.
3. **La métrica de Colombia mezclaba series con películas.** "51,9 M h por USD 1 M" dividía todas las horas del
   Top 10 (99,2 % de series) por el costo mediano de 12 películas; en el Top 10 había solo 2 películas. Se descartó.
4. **El cruce Top 10 - catálogo por nombre tiene homónimos** (*Dahmer* 2022 vs. la película de 2002; *Café con aroma de
   mujer* vs. la serie de 1993). Se midió: no cambia la conclusión (Corea sigue #1).
5. **Un título de figura y una línea del simulador decían más de lo que los datos permiten.** La Figura 9 decía
   "multiplica por 2,6x frente a Popularidad"; el simulador mostraba "mejor retorno: Rumania", que salía de ordenar
   solo por costo. Ambos se corrigieron.
6. **Faltaban fecha de corte y la distinción entre títulos y lugares semanales** en la tendencia del contenido no anglo.

### 7.2 Archivo por archivo

| Archivo | Estado | Qué cambió | Por qué |
| :--- | :---: | :--- | :--- |
| `requirements.txt` | Modificado | `scikit-learn==1.7.0` | Versión fija, la usada en las corridas y en los tests. |
| `.gitignore` y `git rm --cached output/parquet/movielens_eval_sessions.parquet` | Modificado | Las sesiones por usuario salen de git; el archivo **sigue en disco**. | Es historial a nivel de usuario. Quien clone debe correr `python src/rebuild_directors_countries_and_cf.py --cf-only`. `movielens_cf_embeddings.parquet` (un vector por película) sigue en git. |
| `src/rebuild_directors_countries_and_cf.py` | Modificado | Genera `movielens_item_popularity.parquet` y `movielens_usage.json`. | Baseline de popularidad de la clase y medición del uso de MovieLens. |
| `src/ml_popularity.py` | Nuevo | Carga la popularidad de MovieLens. | Un solo lugar para evaluación, ML y Figura 9. |
| `src/evaluate_recommender.py` | Modificado | `Baseline_Popularidad` = MovieLens; IMDb queda como `Baseline_Popularidad_IMDb`; bootstrap contra ambas. | Definición correcta sin esconder el resultado anterior. |
| `src/investment_ml_model.py` | Modificado | Bloque del recomendador con popularidad MovieLens; se eliminó la lista `recommended_hubs_for_project` y se agregó `country_input: false`. | La lista solo ordenaba por costo (siempre salía Rumania). |
| `src/swd_ml_figures.py` y `output/figures/9_curva_pr_auc_recomendador_usuarios.png` | Modificado | Nuevo título de la Figura 9: "El híbrido gana en el Top-10 (2,6x la popularidad), pero esta lo alcanza en listas largas". | El título anterior ("multiplica por 2,6x frente a Popularidad") no se sostenía: en Recall@100 la popularidad gana. |
| `web/js/app.js`, `web/js/ui_helpers.js`, `web/index.html` | Modificado | Caja de benchmark con ambos escenarios y bootstrap; simulador sin la línea de hubs y con la nota "no recibe el país"; eficiencia "n/d" cuando no hay muestra. | Coherencia con los números nuevos. |
| `src/top10_validation.py` | Nuevo | Audita homónimos del Top 10 y genera `top10_homonyms_audit.md/.json`. | Medir el error del cruce por nombre. |
| `src/audit_budgets_and_bias.py`, `src/business_service.py` | Modificado | Eficiencia película contra película, con `n` y bandera de validez; la app muestra "n/d" si no hay muestra. | Reemplaza la métrica que mezclaba series con películas. |
| `src/stage3_history_trends.py` | Modificado | Sección "lugares semanales por país", por año y con la fecha de corte. | Separar títulos distintos de lugares semanales. |
| `tests/test_netflix_system.py` | Modificado | Test 04: el híbrido debe ganar a géneros, a contenido + grafo y a la popularidad por votos de IMDb; contra la popularidad de MovieLens se exige que gane solo en catálogo completo y que en el nicho se reporte con su IC. Test 11: ya no existe `recommended_hubs_for_project`. | Cambios intencionales; el resultado "empate" no debía romper el test. |
| `tests/test_netflix_system.py` (corrección posterior) | Modificado | La verificación de que LambdaMART esté activo pasó a un test propio (`test_04b_lambdamart_reranker_active`), que se saltea si falta `output/parquet/movielens_eval_sessions.parquet` (no está en git) y explica cómo regenerarlo. El resto del test 04 corre siempre. Total: 12 tests. | En un clon limpio el test 04 fallaba por un archivo que no se sube a git. |
| `output/reports/*` y `output/parquet/*` | Regenerados | `recommender_metrics.json`, `recommender_evaluation.md`, `investment_ml_metrics.json` (solo cambió el bloque del recomendador), `financial_and_bias_audit.md`, `country_financials_and_bias.parquet`, `historical_trends_report.md`, `top10_homonyms_audit.*`, `movielens_usage.json`, `movielens_item_popularity.parquet`. | Salidas de lo anterior. |
| `HALLAZGOS_Y_DECISION.md`, `DATOS.md`, `README.md`, esta guía y `GUION_PRESENTACION_25MIN.md` | Modificado | Actualizados con los números de esta ronda. | Que la documentación no contradiga los reportes. |

### 7.3 Antes vs. después (números exactos)

"Antes" = estado al cierre de la primera ronda (commit `83eec84`).

| Tema | Antes | Después |
| :--- | :--- | :--- |
| Popularidad usada como baseline | votos de IMDb | usuarios de MovieLens que calificaron (IMDb como referencia) |
| Nicho (< 350k votos), Recall@10 | híbrido 14,4 % vs. popularidad 6,4 % (IMDb) | popularidad MovieLens **15,2 %** (38/250) vs. híbrido **14,4 %** (36/250): **empate**, −0,8 p.p., IC [−6,8; +5,2] |
| Catálogo completo, Recall@10 | híbrido 13,6 % vs. 0,8 % (IMDb) | popularidad MovieLens **5,2 %** (13/250) vs. híbrido **13,6 %** (34/250): +8,4 p.p., IC [+3,2; +13,6]; **no es victoria**: la comparación favorece al híbrido porque las películas ocultas siempre tienen < 350k votos y nunca son de las más votadas; la válida es la de nicho (empate) |
| Recall@100 | híbrido 33,6 % vs. 37,2 % (IMDb) | popularidad MovieLens **50,0 %** vs. híbrido **33,6 %**: la popularidad gana |
| Recall@50 | híbrido 28,8 % vs. 13,6 % (IMDb) | popularidad MovieLens 32,4 % vs. híbrido 28,8 % |
| MAP (Figura 9) | híbrido 0,0687 vs. 0,0104 (IMDb) | híbrido **0,0687** vs. popularidad MovieLens **0,0265** |
| Cobertura del catálogo | híbrido 35,0 % vs. 0,8 % | híbrido 34,97 % (nicho) y 35,02 % (completo) vs. 0,8 % |
| Híbrido vs. contenido + grafo (nicho) | +7,2 p.p. | +7,2 p.p., IC [+3,6; +11,2] (sin cambios) |
| Uso de MovieLens | no medido | todo `ml-latest-small` (100.836 calificaciones, 610 usuarios, 9.724 películas); solo el **8,11 %** (8.176 calificaciones, 517 usuarios, 1.833 películas) cae en el catálogo internacional; `ml-latest` completo **no se descargó** |
| Era DVD (1997-2009) | no estaba en la tabla de `HALLAZGOS` (estaba en el reporte) | 12.780 títulos anglo, 17.439 no anglo; no anglo: mediana 8 regiones, 69,83 % con >= 5, 592 / 131 títulos en el Top 10 |
| Contenido no anglo en el Top 10 semanal | sin medir | lugares semanales (corte **2023-10-22**): **30,0 %** (2021), **34,8 %** (2022), **37,4 %** (2023), sobre lugares con origen conocido; 25,2 % / 29,3 % / 30,6 % sobre todos los lugares |
| Colombia, horas por USD 1 M | 51,88 (descartado) | no calculable: 99,2 % de horas de series, 2 películas en el Top 10, 12 presupuestos |
| Países con eficiencia válida | 57 con valor | **13 de 57** (>= 10 películas en el Top 10 y >= 10 presupuestos); "n/d" en el resto |
| Homónimos del Top 10 (horas mal asignadas con seguridad) | sin medir | **0,79 %** en el alcance de hubs, **2,65 %** sin EE. UU., **5,89 %** en todo el catálogo cruzado; Corea sigue #1 (9.662,3 M pasa a 9.652,4 M) |
| Corea vs. otros países | "el único país grande que supera el promedio" | el que **más supera el promedio en las dos cosas a la vez** (+0,37 y +5,95; 9.662 M horas); también lo superan Japón, Francia, Dinamarca, Argentina y Bélgica |
| Spearman del ranking de países | 0,693 | **0,693** (probabilidad predicha vs. realidad) y **0,614** (puntaje final vs. realidad) |
| Correlación idiomas-regiones | no informada | **0,887** (casi circular: ambos datos salen de `title.akas`) |
| Variable principal de M1 / M2 | "historial del equipo" | M1: **duración**; M2: **exportación previa del director y del elenco** |
| Validación cruzada | "mejor en los 5 folds" | se guarda solo promedio y desvío: "el mejor **en promedio**" |
| Simulador | línea "mejor retorno: Rumania" | sin esa línea; nota visible "no recibe el país" |
| Tests | 11/11 OK | **12/12 OK** (el test 04 se separó en dos; en un clon limpio, 11 OK y 1 salteado) |

### 7.4 Pendiente (necesita datos externos o descargas grandes)

* **`ml-latest` completo** (cientos de MB): daría más sesiones y menos incertidumbre; podría cambiar el empate con la
  popularidad. No se descargó.
* **Archivos `.tsv.gz` de IMDb:** hacen falta para reconstruir la tabla maestra y corregir los homónimos de raíz (hoy
  solo se miden).
* `node` no está instalado: los archivos JS no se validaron con `node --check`.

### 7.5 Glosario breve (lenguaje simple)

* **Popularidad (de la clase).** Recomendar siempre las películas que más usuarios de MovieLens calificaron. Es un rival
  difícil porque en datos chicos lo popular acierta mucho.
* **Empate estadístico.** La diferencia (−0,8 puntos) es menor que el ruido de medir con 250 sesiones: el intervalo va de
  −6,8 a +5,2 e incluye el cero.
* **Cobertura.** Qué parte del catálogo llega a recomendarse alguna vez. El híbrido recomienda el 35 %; la popularidad
  siempre repite las mismas películas (0,8 %).
* **Lugares semanales.** Cada vez que un título aparece en el Top 10 de un país en una semana. No es lo mismo que contar
  títulos distintos.
* **Homónimo.** Dos obras con el mismo nombre (una serie de 2022 y una película de 2002). Al unir por nombre, el Top 10
  de una puede quedar pegado a la otra.
* **Película contra película.** Comparar horas y costo solo de películas, porque las series no tienen presupuesto público.
* **Spearman 0,693 vs. 0,614.** El primero compara la probabilidad que predice el modelo con lo que pasó; el segundo, el
  puntaje final del ranking (que además suma costo, usuarios de internet y ajuste por el sesgo de IMDb).
* **"El mejor en promedio".** Guardamos el promedio y el desvío de la validación cruzada, no cada partición; por eso no
  se puede decir que ganó en las cinco.
