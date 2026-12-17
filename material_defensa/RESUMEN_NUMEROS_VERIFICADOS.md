# Resumen de números verificados (auditoría técnica)

Todo sale de ejecutar el código y leer `output/reports/`. Base de comparación ("antes") = commit `83eec84`
("Revision codigo"). Nada de esto está commiteado. Tests: **12/12 OK** (`python -m unittest discover -s tests -v`; en un clon limpio, 11 OK y 1 salteado).

---

## 1. Qué cambió (archivos) y por qué

`git diff HEAD --stat`: 22 archivos modificados, +402 / −109 líneas (igual con `-w`; los avisos de LF/CRLF son solo de
Windows, no hay cambios masivos de formato). Más archivos nuevos y uno sacado del tracking.

| Archivo | Estado | Qué cambió | Por qué |
| :--- | :---: | :--- | :--- |
| `requirements.txt` | Modif. | `scikit-learn==1.7.0` (antes `>=1.4.0`) | Versión fija; es la que está instalada y con la que corrieron los tests. |
| `src/rebuild_directors_countries_and_cf.py` | Modif. | Genera `movielens_item_popularity.parquet` (usuarios distintos que calificaron cada película, sin los pares ocultos) y `output/reports/movielens_usage.json` | Baseline de popularidad de la clase 12 y medir cuánto de MovieLens se usa. |
| `src/ml_popularity.py` | **Nuevo** | Carga el baseline de popularidad de MovieLens | Un solo lugar para evaluación, ML y figura 9. |
| `src/evaluate_recommender.py` | Modif. | `Baseline_Popularidad` = MovieLens; la popularidad por votos de IMDb queda como `Baseline_Popularidad_IMDb` (referencia); bootstrap contra ambas | Definición correcta del baseline, sin esconder el resultado anterior. |
| `src/investment_ml_model.py`, `src/swd_ml_figures.py` | Modif. | Bloque de recomendador (Figura 9) con popularidad MovieLens; título de la Figura 9 reescrito (ya no promete "multiplica por Nx"); se quitó la lista "mejor retorno por USD 20M" del simulador (`recommended_hubs_for_project`) y se agregó `country_input: false` | El título anterior no se sostenía; la lista solo ordenaba por costo (siempre salía Rumania). |
| `web/js/app.js`, `web/js/ui_helpers.js`, `web/index.html` | Modif. | Caja de benchmark con ambos escenarios, bootstrap y popularidad MovieLens/IMDb; simulador sin línea de hubs y con nota "no recibe el país"; eficiencia "n/d" cuando no hay muestra | Coherencia con los números nuevos. |
| `src/top10_validation.py` | **Nuevo** | Audita el cruce por nombre Top 10 ↔ catálogo (homónimos); genera `top10_homonyms_audit.md/.json` | Tarea 7. |
| `src/audit_budgets_and_bias.py`, `src/business_service.py` | Modif. | Eficiencia **película vs. película**, con `n` y bandera de validez; el servicio devuelve `None` si no hay muestra | Tarea 6. |
| `src/stage3_history_trends.py` | Modif. | Nueva sección "lugares semanales por país" por año, con fecha de corte | Tarea 8. |
| `tests/test_netflix_system.py` | Modif. | Test 04 ya no exige que el híbrido gane a la popularidad de MovieLens en el pool de nicho (solo que se reporte con IC); exige que gane a géneros, contenido+grafo y popularidad IMDb, y a la popularidad MovieLens en catálogo completo. Test 11: sin `recommended_hubs_for_project` | Cambios intencionales; ver §2. |
| `.gitignore` + `git rm --cached output/parquet/movielens_eval_sessions.parquet` | Modif. | Sesiones por usuario fuera de git, **el archivo sigue en disco** | Tarea 4. |
| `output/…` | Regenerados | `recommender_metrics.json`, `recommender_evaluation.md`, `investment_ml_metrics.json` (solo cambió el bloque del recomendador), `financial_and_bias_audit.md`, `country_financials_and_bias.parquet`, `historical_trends_report.md`, `top10_homonyms_audit.*`, `movielens_usage.json`, `movielens_item_popularity.parquet`, Figura 9, `ml_greenlight_simulator.pkl` | Salidas de lo anterior. |

**Tracking de MovieLens (tarea 4):** `movielens_eval_sessions.parquet` (historial por usuario: `user_id`, películas vistas,
objetivo) → sacado de git e ignorado. `movielens_cf_embeddings.parquet` (un vector por película, no por usuario) → **se
mantiene trackeado**. `movielens_item_popularity.parquet` (conteo por película) → nuevo, trackeable. Quien clone el repo
debe descargar MovieLens y correr `python src/rebuild_directors_countries_and_cf.py --cf-only` para recrear las sesiones.

---

## 2. Antes vs. después (números finales)

### 2.1 Recomendador (`recommender_metrics.json`, 250 sesiones, 160 usuarios, 0 compartidos con LambdaMART)

| Indicador | Antes | Después |
| :--- | :---: | :---: |
| Baseline de popularidad | votos de IMDb | **usuarios de MovieLens que calificaron** (+ IMDb como referencia) |
| **Nicho < 350k votos**, Recall@10: popularidad MovieLens | — | **15,2 %** (38/250), NDCG 0,0918 |
| Nicho, Recall@10: **híbrido** | 14,4 % (36/250) | **14,4 %** (36/250), NDCG 0,0800 |
| Nicho, híbrido − popularidad MovieLens | — | **−0,8 p.p., IC [−6,8; +5,2]** → **empate estadístico; el híbrido NO gana** |
| Nicho, popularidad IMDb (referencia) | 6,4 % | 6,4 % (híbrido +8,0 p.p., IC [+2,8; +13,2]) |
| Nicho, contenido + grafo / géneros | 7,2 % / 3,2 % | 7,2 % / 3,2 % (híbrido +7,2 p.p., IC [+3,6; +11,2] sobre contenido+grafo) |
| **Catálogo completo**, Recall@10: popularidad MovieLens | 0,8 % (IMDb) | **5,2 %** (13/250), NDCG 0,0192 |
| Catálogo completo, híbrido | 13,6 % | **13,6 %** (34/250), NDCG 0,0771 |
| Catálogo completo, híbrido − popularidad MovieLens | +12,8 (vs. IMDb) | **+8,4 p.p., IC [+3,2; +13,6]**; **no es victoria**: la comparación favorece al híbrido porque las películas ocultas siempre tienen < 350k votos y nunca son de las más votadas; la válida es la de nicho (empate) |
| Cobertura de catálogo | híbrido 35,0 % / popularidad 0,8 % | híbrido **34,97 %** (nicho) y **35,02 %** (completo); popularidad MovieLens **0,8 %** |
| Diversidad intra-lista (nicho) | híbrido 54,7 % | híbrido 54,7 %, popularidad MovieLens 74,3 % |
| **Figura 9 / bloque ML**: MAP híbrido vs. popularidad MovieLens | 0,0687 vs. 0,0104 (IMDb) | **0,0687 vs. 0,0265** |
| Recall@50 / @100, híbrido vs. popularidad MovieLens | 28,8 / 33,6 vs. 13,6 / 37,2 (IMDb) | 28,8 / 33,6 vs. **32,4 / 50,0** → la popularidad MovieLens **supera al híbrido en listas largas** |

**Lectura honesta:** contra la popularidad de la clase, el híbrido empata en el pool de nicho, que es la comparación
válida, y pierde en listas largas (K = 50 y 100). En el catálogo completo da 13,6 % contra 5,2 %, pero esa comparación
lo favorece: las películas ocultas nunca son de las más votadas. Gana con claridad a géneros, a contenido+grafo y a la popularidad por
votos de IMDb. Su ventaja real es la **cobertura** (recomienda el 35 % del catálogo contra 0,8 %).

**Uso de MovieLens (tarea 3, `movielens_usage.json`):** se usa **todo** `ml-latest-small` (100.836 calificaciones, 610
usuarios, 9.724 películas calificadas). El único recorte es de diseño: quedarse con películas del catálogo internacional
sin EE. UU.: 1.833 películas vinculadas = **8.176 calificaciones (8,11 %)** de 517 usuarios; 283 usuarios con 4 o más
títulos que les gustaron; 267 con sesiones; 440 sesiones; 441 pares ocultos sacados del entrenamiento; 7.735
calificaciones de entrenamiento. Las sesiones y vectores regenerados desde el zip salen idénticos entre corridas.

### 2.2 Tendencias históricas (`historical_trends_report.md`)

| Indicador | Antes | Después |
| :--- | :---: | :---: |
| **Brecha 1997–2009** | La tabla de `HALLAZGOS_Y_DECISION.md` saltaba de VHS a streaming temprano | **No hay brecha en el código ni en el reporte**: `TECH_ERAS` en `config.py` ya tiene `DVD_Era (1997-2009)`. Faltaba solo en la tabla de `HALLAZGOS`. |
| DVD anglo | — | 12.780 títulos, mediana 12 regiones, 95,27 % con ≥ 5, 65,34 % con ≥ 10, 592 en Top 10, 2.701,1 M h |
| DVD no anglo | — | 17.439 títulos, mediana 8, 69,83 % con ≥ 5, 39,78 % con ≥ 10, 131 en Top 10, 752,7 M h |
| **Lugares semanales no anglo (% sobre los que tienen origen)** | no existía | **2021: 30,0 % · 2022: 34,8 % · 2023: 37,4 %** |
| Lugares no anglo sobre todos los lugares (incluye "sin origen") | — | 25,2 % · 29,3 % · 30,6 % |
| Lugares sin origen (no cruzan con el catálogo) | — | 16,1 % · 15,9 % · 18,2 % |
| Fecha de corte del Top 10 | — | **2023-10-22** (inicio 2021-07-04; 225.760 lugares; 26 / 52 / 43 semanas por año) |
| Títulos distintos no anglo vs. anglo (SVOD) | 1.547 vs. 1.121 | 1.547 vs. 1.121 (sin cambios; **no es lo mismo** que lugares) |

El "~27 % → ~36 %" que se esperaba **no se reproduce** con ninguna de las dos formas de medirlo: da 30,0 → 37,4 (con
origen conocido) o 25,2 → 30,6 (sobre todos). Con la categoría English/Non-English del Top 10 global (solo títulos que
están en el ranking global) da 31,6 % → 33,1 % → 38,3 %. Usar los números de la tabla.

### 2.3 Costo de Colombia / eficiencia (`financial_and_bias_audit.md`)

| Indicador | Antes | Después |
| :--- | :---: | :---: |
| Colombia, horas Top 10 por USD 1 M | **51,88** | **no calculable** (marcada inválida) |
| Motivo | — | **99,2 % de sus horas son de series** (1.532 M h de series vs. 12,6 M h de películas); solo **2 películas** (con horas) y 6 series en el Top 10; el costo sale de **12 películas** con presupuesto |
| Métrica nueva | horas totales / costo mediano de películas (mezcla) | horas **por película** en el Top 10 / costo mediano de películas, **solo con ≥ 10 películas en el Top 10 y ≥ 10 presupuestos** |
| Países con métrica válida | 57 con valor | **13 de 57** |

Valores válidos (M h por USD 1 M, solo películas; n películas Top 10 / n presupuestos): PL 8,02 (33/59), BR 7,07
(18/99), TR 6,01 (21/60), ES 5,17 (26/288), DE 4,86 (17/198), AR 4,07 (10/70), MX 3,95 (19/85), CA 3,20 (12/295), IN
2,71 (74/822), FR 2,59 (23/700), **KR 2,21 (19/164)**, IT 2,03 (19/200), JP 1,74 (17/185). Corea: **96,0 % de sus horas
son de series**, así que esta métrica (solo películas) no mide su fortaleza. Series: sin métrica de eficiencia (no hay
presupuesto público).

### 2.4 Homónimos en el Top 10 (`top10_homonyms_audit.md`)

| Alcance | Títulos mal asignados (seguro) | Horas mal asignadas (seguro) | Sospechosos (incluye seguros) |
| :--- | :---: | :---: | :---: |
| Todo el catálogo cruzado (4.471 títulos, 78.454,5 M h) | 89 (1,99 %) | **5,89 %** (4.618,3 M h) | 9,9 % de las horas |
| Sin EE. UU. (2.113 títulos, 33.682,7 M h) | 40 (1,89 %) | **2,65 %** | 6,17 % |
| **Alcance de la matriz de hubs** (sin EE. UU., desde 2015; 1.763 títulos, 31.306,6 M h) | 27 (1,53 %) | **0,79 %** (245,9 M h) | 0,91 % |

* **Seguro** = categoría del Top 10 (Films/TV) distinta del tipo asignado, o título estrenado después de su última semana
  en el Top 10. **Sospechoso** = además, película > 5 años o serie > 15 años anterior a su primera semana.
* Ejemplos: *Dahmer* (serie 2022) asignada a la película de 2002 (962,5 M h, EE. UU.); *The Lincoln Lawyer* (641,3 M h) y
  *The Watcher* (395,0 M h), todas EE. UU. En hubs: *Barbarians* (GB), *Blackout* (IN), *My Happy Marriage* y *First Love* (JP).
* ***Café con aroma de mujer***: asignada a la serie colombiana de 1993 (826 votos), 813,5 M h, marcada sospechosa, pero
  **fuera del alcance de la matriz de hubs** (estreno < 2015), así que no infla las 1.545 M h de Colombia.
* Error por país (alcance de hubs): KR 0,1 %, ES 0,0 %, CO 0,0 %, BR 0,0 %, FR 0,67 %, GB 2,31 %, IN 3,34 %, TR 3,49 %, **JP 7,57 %**.
* **Corea del Sur sigue primera** en horas (9.662,3 M → 9.652,4 M excluyendo los dudosos). Cambia solo el 2.º/3.º puesto:
  GB (3.969,7 → 3.877,9) queda debajo de ES (3.961,9).
* **No se corrigió el maestro**: exigiría reconstruirlo desde `title.akas` y los `.tsv.gz` (no están), y esas horas alimentan la
  etiqueta de éxito del ML. La auditoría financiera por película sí excluye los mal asignados seguros.

### 2.5 Corea vs. Japón vs. Francia (`international_hubs_metrics.parquet`; benchmark: rating 6,51 y 13,59 regiones)

| | Títulos | Rating bayesiano (lift) | Regiones (lift) | % títulos excelentes | Títulos Top 10 | Horas Top 10 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Corea del Sur** | 955 | 6,88 (**+0,37**) | 19,54 (**+5,95**) | 28,5 % | 213 | **9.662,3 M** |
| Japón | 4.389 | 6,64 (+0,13) | 14,92 (+1,33) | 18,6 % | 185 | 760,6 M |
| Francia | 1.985 | 6,56 (+0,05) | 17,27 (+3,68) | 7,4 % | 102 | 1.191,6 M |

**Importante:** Corea **no** es "el único país grande que supera el benchmark en calidad y alcance". Con ≥ 300 títulos
también lo superan en ambos Francia (+0,05 / +3,68), Japón (+0,13 / +1,33), Dinamarca (+0,09 / +1,89), Argentina
(+0,09 / +0,09) y Bélgica (+0,02 / +5,30). Corea tiene el **mayor margen** en las dos (rating ~2,8 veces el de Japón,
alcance ~1,6 veces el de Francia) y, por mucho, más horas.

### 2.6 Ranking de países: fórmula y Spearman (`investment_ml_metrics.json`, `country_ml_greenlight_scores.parquet`)

Puntaje 0–100 = Hill( `LCB90 de la probabilidad conjunta (top 30 % de títulos del país, Empirical Bayes m0 = 18)` ×
`(0,76 + 0,24 × factor de eficiencia de costo)` × `factor de sesgo IMDb^0,65` × `factor de usuarios de internet` ×
`0 si es mercado restringido` ). Es decir: **probabilidad predicha** + **costo mediano** + **sesgo de IMDb
(`selection_bias_multiplier`)** + **usuarios de internet** + **restricción SVOD**.

| Spearman (35 países abiertos, test) | Valor |
| :--- | :---: |
| Probabilidad predicha (éxito + intl., EB) vs. realidad | **0,693** |
| **Puntaje final** del ranking vs. realidad | **0,614** |
| Top 30 % predicho vs. realidad del top 30 % | 0,632 |
| Puntaje final vs. realidad del top 30 % | 0,560 |
| Puntaje final vs. probabilidad predicha | 0,891 |

El 0,693 mide la **probabilidad**, no el puntaje compuesto (0,614). Agregar costo, sesgo e internet baja la correlación con el
éxito observado: son ajustes de negocio, no de predicción.

### 2.7 Otros chequeos

| Chequeo | Resultado |
| :--- | :--- |
| Correlación idiomas–regiones (`title.akas`, `master`, n = 132.887) | **Pearson 0,887** (~0,89), Spearman 0,786. Sin EE. UU. (n = 83.836): Pearson 0,835 / Spearman 0,769 |
| Variable que más pesa en **M1 (éxito)** | **Duración (min)**, 0,390 de |SHAP| medio; luego historial de éxito del elenco (0,213), del director (0,199) e hibridación de géneros (0,189) |
| Variable que más pesa en **M2 (internacionalización)** | **Tasa de exportación previa del director** (0,383), prácticamente empatada con la del elenco (0,380); luego guionista (0,216). Es historial/exportación del equipo |
| CV de 5 folds | **Solo promedio y desvío** (`pr_auc_mean/std`, `roc_auc`, `f1`, `log_loss_mean`); **no se guardan los puntajes de cada fold** |
| Botón **Ampliar** del grafo | Abre un explorador a pantalla completa (`/api/user/graph-network`), 1 salto → 2 saltos. Sin historial muestra una "red semilla internacional"; con perfil activo (clics, "me gusta") muestra la red personalizada. Clic en un actor busca su filmografía. También se abre desde Inicio. Para la demo: **dar "me gusta" antes** de ampliar. |
| Línea "mejor retorno: Rumania" | Salía de `exitos_esperados = (20 / costo del país) × P(conjunta) × sesgo`: como la probabilidad es igual para todos los países, ordenaba solo por costo (Rumania, Colombia, Polonia…). **Eliminada** del simulador y de la API; ahora la interfaz dice que no recibe el país |
| Tests | **12/12 OK** (`Ran 12 tests`, `OK`); en un clon limpio `OK (skipped=1)`: se saltea el test de LambdaMART si faltan las sesiones de MovieLens |

---

## 3. Pendiente (necesita datos externos o descargas grandes)

1. **MovieLens más grande.** Con `ml-latest-small` solo el 8,11 % de las calificaciones (8.176) cae en el catálogo
   internacional, y la evaluación tiene 250 sesiones (IC anchos). Una versión mayor (`ml-latest` o `ml-32m`, del orden de
   cientos de MB comprimidos; verificar tamaño exacto en grouplens.org) daría muchas más sesiones y un filtrado
   colaborativo mucho más fuerte, y podría cambiar el empate con la popularidad. **No se descargó**: decidilo vos; pediría tu permiso con nombre, origen y tamaño.
2. **`.tsv.gz` de IMDb** (title.akas, basics, ratings, crew): hacen falta para reconstruir el maestro y **corregir los homónimos de
   raíz** (hoy solo medidos) y para regenerar `series_episodes` y `ml_raw_anomalies` (sin script actual).
3. **Tendencia 27 % → 36 %**: no coincide con los datos (30,0 → 37,4); definir cuál método se presenta.
4. `node` ya está instalado: `web/js/app.js` pasa `node --check`; los tests solo revisan que los JS existan.
5. `material_defensa/.Rhistory` apareció en la carpeta; no es mío, lo dejé como estaba.
6. El simulador sigue sin recibir país: sus "probabilidades" comparan perfiles de equipo, no son pronósticos.

---

## 4. Frases prohibidas o corregidas para el siguiente paso

| Frase | Estado |
| :--- | :--- |
| "**2,25 veces** más que lo más popular" / "el doble que popularidad" (14,4 % vs. 6,4 %) | **ELIMINAR.** Ese 6,4 % es la popularidad por votos de IMDb. Con la definición de la clase (usuarios de MovieLens) el nicho da 15,2 % para popularidad: el híbrido **empata (−0,8 p.p., IC [−6,8; +5,2])**. Solo se puede decir "supera a popularidad por votos de IMDb (6,4 %), a géneros y a contenido + grafo". |
| "El híbrido gana a popularidad con IC > 0" | Solo en catálogo completo: **+8,4 p.p., IC [+3,2; +13,6]** (5,2 % vs. 13,6 %), escenario favorable al híbrido porque los objetivos tienen < 350k votos. |
| "16 veces" / "12,8 p.p." (vs. popularidad IMDb en catálogo completo) | **Eliminar.** |
| "El híbrido supera a la popularidad en Recall@50/100" | **Falso**: popularidad MovieLens 32,4 % / 50,0 % vs. híbrido 28,8 % / 33,6 %. |
| Ventaja a defender del recomendador | **Cobertura (35 % vs. 0,8 %)** y que supera a modelos de contenido/géneros. **No** decir que gana en el catálogo completo: esa comparación lo favorece (las películas ocultas nunca son de las más votadas). |
| "MAP 0,0704" | Obsoleto. Vigente: híbrido **0,0687** vs. popularidad MovieLens **0,0265**. |
| "Corea es el único país grande que supera el benchmark en calidad **y** alcance" | **Eliminar.** Usar: "Corea tiene el mayor margen en calidad (+0,37) y alcance (+5,95), 213 títulos y 9.662 M h en el Top 10". |
| "Colombia: 51,9 M h por USD 1 M" / "Colombia es la más eficiente" | **Eliminar.** Métrica inválida (99,2 % series, 2 películas, 12 presupuestos). Se puede decir que Brasil (7,07), Turquía (6,01), España (5,17) y México (3,95) son eficientes **en películas**. |
| "Corea es cara y poco eficiente" | Matizar: solo se midió en películas (2,21); el 96 % de sus horas son series, sin métrica de costo. |
| "Mediana 13 regiones y 85,17 %" | Obsoleto. Vigente: **11 regiones y 82,67 %**. |
| "~27 % → ~36 %" de lugares no anglo | No se reproduce. Usar **30,0 % (2021) → 34,8 % → 37,4 % (2023)** y aclarar fecha de corte **2023-10-22**, 2021 desde julio. No mezclar con "1.547 vs. 1.121 títulos". |
| "Spearman 0,693 del ranking de países" | Precisar: 0,693 = **probabilidad predicha** vs. realidad; el **puntaje final** vs. realidad es **0,614**. |
| "Mejor retorno: Rumania" / hubs en el simulador | **Eliminado.** El simulador no recibe país. |
| "Las eras saltan de VHS a streaming" | Falso: hay era DVD (1997-2009); agregar su fila a la tabla. |
| "Efecto causal puro", "Heckman Etapa-0", "Fréchet", "0 % fuga", "Classifier Chain" | Siguen prohibidas (ver `CAMBIOS_Y_EXPLICACION_PROYECTO.md`). |
| "Horas del Top 10 100 % bien asignadas" | **No decirlo.** Error medido: 0,79 % de las horas en el alcance de hubs (seguro), 2,65 % sin EE. UU., 5,89 % en todo el catálogo cruzado. |
| "La app tiene los números del benchmark fijos" | Ya no: la caja de benchmark lee `recommender_metrics.json` y muestra ambos escenarios y la popularidad de MovieLens. |
