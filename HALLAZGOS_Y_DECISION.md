# Hallazgos y decisión

**Pregunta central:** ¿Dónde debería invertir Netflix en producción internacional y cómo asegurar que esos
títulos se descubran?

**Respuesta corta:**
1. **Dónde:** Corea del Sur como hub principal: es #1 tanto en la matriz descriptiva (calidad, alcance y horas) como
   en el ranking del modelo ML, y en el set de test es el país con mayor proporción de títulos a la vez
   exitosos e internacionales (35,4 %). No es el único país por encima del promedio, pero es el que más lo supera en calidad y
   en alcance a la vez (+0,37 y +5,95) y el que más horas acumula (9.662 M). Segunda línea: Japón, India y Turquía
   (top 5 no anglo del modelo) y España (segundo país en horas vistas del Top 10). Para co-producciones de bajo costo
   en películas: Brasil, Polonia, Turquía y México (Colombia quedó sin dato válido, ver Tendencia 3). China, Rusia e
   Irán quedan fuera de la inversión propia (sin servicio directo de Netflix).
2. **Qué:** series de drama, crimen y thriller, con equipos que ya exportaron antes (director, guionista y elenco con
   historial internacional), y localizadas en al menos 4 idiomas desde el lanzamiento. La localización es una
   hipótesis a probar con datos reales (correlación idiomas-regiones de 0,887, pero ambos datos salen de la misma fuente).
3. **Cómo se descubren:** con el recomendador híbrido. Contra "lo más popular" (definido como los usuarios de
   MovieLens que calificaron cada película) **empata** en el segmento de nicho (14,4 % vs. 15,2 %), que es la
   comparación válida. En el catálogo completo da 13,6 % vs. 5,2 %, pero esa comparación lo favorece: las películas
   ocultas siempre tienen menos de 350.000 votos, así que nunca son de las más votadas, que son las que recomienda la
   popularidad. Su ventaja real es la **cobertura**: recomienda el 35 % del catálogo (la popularidad, 0,8 %); además
   supera a los modelos de solo géneros y de contenido + grafo.

Todos los números salen de `output/reports/` (archivo indicado en cada sección). Las fuentes están en `DATOS.md`.

---

## 1. Los datos y cómo los preparamos

* Cruzamos IMDb (títulos, ratings, regiones e idiomas de `title.akas`, crew), el Top 10 de Netflix (horas vistas,
  2021-07 a 2023-10), TMDB/Wikidata (país de producción y presupuestos reales) y MovieLens (ratings de usuarios).
* Pasamos todo a Parquet con DuckDB, con tipos chicos y filtros tempranos. Medimos memoria con `tracemalloc`
  (`mem_profile_report.json`): leer `title_basics` con todas las columnas ocupa **282 MB** en un DataFrame de pandas;
  leer solo 4 columnas de 2015-2023 con `category`/`int16` ocupa **3,1 MB**. Con `title_ratings`, filtrar
  `numVotes >= 100` al leer baja de **122 MB a 27 MB**.
* Joins 1:1 por `tconst` (la tabla maestra tiene 132.887 filas y 132.887 `tconst` distintos: no se multiplicaron filas).
* Rating bayesiano (C = 6,82, m = 1.002 votos) para que un título con 50 votos de 9,5 no le gane a uno con
  50.000 votos de 8,4.
* País de origen verificado con TMDB: `title.akas` asignaba ~8.000 obras de Hollywood a otros países por sus
  doblajes. Excluimos EE. UU. del análisis de inversión y del recomendador.
* **Homónimos en el Top 10.** El Top 10 de Netflix se une al catálogo por nombre del título, y a veces el nombre
  coincide con otra obra (por ejemplo, *Dahmer* de 2022 contra la película de 2002; *Café con aroma de mujer* contra la
  serie colombiana de 1993). Lo medimos (`top10_homonyms_audit.md`): quedan mal asignadas con seguridad el **0,79 %**
  de las horas en el alcance de la matriz de hubs (sin EE. UU., desde 2015), el **2,65 %** sin EE. UU. y el **5,89 %**
  en todo el catálogo cruzado. Corea del Sur sigue primera (9.662,3 M pasa a 9.652,4 M excluyendo los dudosos); solo
  cambian el segundo y tercer puesto entre Reino Unido y España. *Café con aroma de mujer* quedó fuera del alcance de
  hubs (estreno anterior a 2015). No reconstruimos la tabla maestra porque faltan los archivos crudos `.tsv.gz` de IMDb.
* Cascada de filtros (`waterfall_population_report.md`): 1.130.064 títulos → 132.887 con >= 100 votos →
  83.836 internacionales → 39.608 en la app (>= 500 votos) → 35.967 en el corpus ML (2015-2023).

## 2. Tendencias del mercado (con su recomendación)

### Tendencia 1: el contenido no anglosajón ganó alcance en la era del streaming
Fuente: `historical_trends_report.md` (regiones = regiones con título registrado en `title.akas`).

| Era | Mediana de regiones (no anglo) | Títulos no anglo con >= 5 regiones | Brecha con anglo (>= 5 regiones) |
| :--- | :---: | :---: | :---: |
| VHS (1980-1996) | 8 | 72,87 % | 25,1 p.p. |
| DVD (1997-2009) | 8 | 69,83 % | 25,4 p.p. |
| Streaming temprano (2010-2016) | 9 | 74,77 % | 19,5 p.p. |
| SVOD global (2017-2024) | 11 | 82,67 % | 12,9 p.p. |

En el Top 10 de Netflix, el contenido no anglo de 2017-2024 aporta **1.547 títulos** (vs. 1.121 anglo), aunque
menos horas (**27.017 M** vs. 38.983 M). La era DVD (1997-2009) ya estaba en `historical_trends_report.md` (12.780 títulos
anglo y 17.439 no anglo); lo que faltaba era su fila en esta tabla.

**Títulos distintos no es lo mismo que lugares semanales.** Los 1.547 vs. 1.121 cuentan cada título una vez. Si en
cambio contamos los *lugares* en los Top 10 semanales por país (un título en un país en una semana; 225.760 lugares
entre 2021-07-04 y el corte del **2023-10-22**), el contenido no anglo ocupa, sobre los lugares con origen conocido:

| Año | Semanas | Lugares | % no anglo (con origen conocido) |
| :--- | :---: | :---: | :---: |
| 2021 (desde julio) | 26 | 48.880 | 30,0 % |
| 2022 | 52 | 96.900 | 34,8 % |
| 2023 (hasta octubre) | 43 | 79.980 | 37,4 % |

Sobre todos los lugares (incluyendo los sin origen, entre el 15,9 % y el 18,2 %) los porcentajes son 25,2 %, 29,3 % y 30,6 %.
2021 y 2023 son años parciales, por eso comparamos porcentajes y no totales.

**Qué es "no anglo".** Todos los países de origen menos EE. UU. y Reino Unido (en el reporte, "Anglo (US/GB)").
Por eso Canadá y Australia cuentan como no anglo.

**Recomendación:** seguir moviendo producción hacia originales no anglosajones: ganan lugares en el Top 10 cada año
(de 30,0 % en 2021 a 37,4 % en 2023), aunque todavía son minoría y tienen menos horas por título.
**Cautela:** es una tendencia temporal, no un efecto causal; IMDb registra más títulos alternativos en obras recientes,
y el Top 10 de Netflix solo existe desde 2021.

### Tendencia 2: la localización multi-idioma se asocia con mucho más alcance
Fuente: `localization_association_report.md` y `localization_and_genre_matrix.json`.

Comparando títulos del mismo país, género, lustro, formato, duración y reputación previa del director, los que
tienen >= 4 idiomas registrados aparecen en **+12,25 regiones** más (IC 95 %: 11,74 a 12,76; 2,08x), sobre
8.257 títulos localizados vs. 28.940 controles. La diferencia cruda era +15,11: el ajuste explica una parte, pero
la asociación se mantiene. Por país, el mayor aumento está en Dinamarca (+17,7), Brasil (+17,2), Turquía (+16,6)
y España (+16,6).
**Recomendación:** presupuestar doblaje/subtítulos en al menos 4 idiomas desde el estreno, priorizando mercados
con mucho margen (Brasil, Turquía, España).
**Cautela:** es una **asociación ajustada por covariables pre-estreno, no un efecto causal**. Idiomas y regiones
salen ambos de `title.akas` (su correlación en la tabla maestra es de **0,887**, casi circular), y puede haber confusores
no observados (marketing, acuerdos de distribución). Tomarla como una hipótesis a probar con datos reales, no como garantía.

### Tendencia 3: el costo por hora vista varía muchísimo entre mercados
Fuente: `financial_and_bias_audit.md` (presupuestos reales en USD 2024).

**Corrección importante.** La versión anterior de esta tabla dividía **todas** las horas del Top 10 de cada país por el
costo mediano de **películas**. Pero la mayoría de esas horas son de series, que no tienen presupuesto público. El
caso extremo era Colombia ("51,9 M h por USD 1 M"): el **99,2 %** de sus horas son de series, solo **2** películas
figuran en el Top 10 y el costo sale de **12** presupuestos. **Ese número se descartó.**

La métrica nueva es película contra película: horas promedio por película del país en el Top 10, dividido por el costo
mediano de sus películas auditadas. Solo se calcula con **al menos 10 películas en el Top 10 y al menos 10
presupuestos**: cumplen **13 de 57 países**; el resto queda como "n/d".

| País | Costo mediano (USD 2024) | Películas auditadas | Películas en Top 10 | Horas por USD 1 M (solo películas) |
| :--- | :---: | :---: | :---: | :---: |
| Polonia | 2,79 M | 59 | 33 | 8,02 M h |
| Brasil | 2,87 M | 99 | 18 | 7,07 M h |
| Turquía | 2,96 M | 60 | 21 | 6,01 M h |
| España | 5,67 M | 288 | 26 | 5,17 M h |
| México | 3,38 M | 85 | 19 | 3,95 M h |
| India | 4,21 M | 822 | 74 | 2,71 M h |
| Corea del Sur | 9,29 M | 164 | 19 | 2,21 M h |
| Japón | 6,51 M | 185 | 17 | 1,74 M h |

(También válidos: Alemania 4,86, Argentina 4,07, Canadá 3,20, Francia 2,59 e Italia 2,03.)

**Recomendación:** combinar un hub premium (Corea: costo mediano más alto, pero el mayor volumen de horas, 9.662 M en
el Top 10, el 96,0 % de ellas de series) con co-producciones de bajo costo en películas (Brasil, Polonia, Turquía,
México). La métrica de Corea (2,21) mide solo películas, no su fortaleza en series, que no tienen presupuesto público.
**Cautela:** esta eficiencia no incluye series ni licencias, y las horas del Top 10 solo cubren 2021-07 a 2023-10.

## 3. Dónde invertir: países

### Matriz de hubs (descriptiva, 2015-2024)
Fuente: `hubs_decision_matrix.md` / `international_hubs_metrics.parquet`. Benchmark: rating bayesiano 6,51 y 13,59
regiones promedio.

* **Corea del Sur:** 955 títulos, rating 6,88 (+0,37 sobre el benchmark), 19,5 regiones (+5,95), 213 títulos en el
  Top 10 y 9.662 M de horas. Es el país que **más supera el promedio en las dos cosas a la vez**. Con al menos 300
  títulos, Japón (+0,13 / +1,33), Francia (+0,05 / +3,68), Dinamarca (+0,09 / +1,89), Argentina (+0,09 / +0,09) y
  Bélgica (+0,02 / +5,30) también superan el promedio en calidad y alcance, pero con márgenes mucho menores. Las
  horas de Corea son en su mayoría de series (96,0 %).
* **España:** 3.962 M de horas y 65 títulos en Top 10, con calidad y alcance en el promedio.
* **Japón, Francia, Alemania, India, Brasil, México, Turquía, Polonia:** volumen y tracción probados.
* **China, Rusia, Irán, Corea del Norte, Bielorrusia:** sin servicio directo de Netflix; solo licencias.

La ventana 2021-2024 (período con Top 10 oficial) mantiene el ranking: Spearman 0,934 contra 2015-2024, con
Corea, España y Francia como top 3 (`localization_and_genre_matrix.json`).

### Modelos de machine learning (predicción pre-estreno)
Fuente: `investment_ml_metrics.json`. Corpus: 35.967 títulos no estadounidenses 2015-2023, solo con variables
conocidas **antes** del estreno (género, formato, duración, historial previo del director, guionista y elenco,
presupuesto real o estimado, texto del pitch). El país se reemplaza por variables anónimas para que el modelo no
"memorice" países.

Entrenamos dos clasificadores:
* **M1 Éxito:** rating bayesiano alto (prevalencia en test: 15,9 %).
* **M2 Internacionalización:** distribución amplia en regiones (prevalencia en test: 35,7 %).

Split estratificado 70/15/15 (Train/Validación/Test). Comparamos 5 modelos con validación cruzada de 5 folds sobre
Train y elegimos el de **mayor PR-AUC promedio en CV** (desempate: Brier en validación). Usamos PR-AUC porque las
clases están desbalanceadas y Brier porque nos importa que la probabilidad sea creíble (calibrada).

| Modelo | M1 PR-AUC CV (media ± desvío) | M2 PR-AUC CV (media ± desvío) |
| :--- | :---: | :---: |
| Regresión Logística (baseline) | 0,404 ± 0,014 | 0,703 ± 0,005 |
| Árbol de decisión | 0,353 | 0,658 |
| Random Forest | 0,418 | 0,706 |
| XGBoost | 0,422 | 0,713 |
| **LightGBM (campeón)** | **0,426 ± 0,011** | **0,714 ± 0,002** |

**Baseline vs. campeón en test (datos nunca usados para elegir):**

| Métrica (test) | M1 LR | M1 LightGBM | M2 LR | M2 LightGBM |
| :--- | :---: | :---: | :---: | :---: |
| PR-AUC | **0,441** | 0,439 | 0,711 | **0,712** |
| ROC-AUC | 0,777 | **0,787** | 0,793 | **0,803** |
| Brier (menor es mejor) | 0,112 | **0,110** | 0,170 | **0,167** |
| Log-loss (menor es mejor) | 0,366 | **0,362** | 0,512 | **0,505** |

* **Lectura honesta:** la mejora de LightGBM sobre la Regresión Logística es **chica**. En test, la PR-AUC de M1 es
  prácticamente igual (la LR queda 0,002 arriba); LightGBM gana en ROC-AUC, Brier y log-loss en ambos modelos, es
  decir, ordena un poco mejor y sus probabilidades están mejor calibradas. Lo elegimos porque capta interacciones
  (por ejemplo, duración × formato o historial del equipo × género) sin que tengamos que crearlas a mano, y porque
  fue el **mejor en promedio** en la validación cruzada (el proyecto guarda el promedio y el desvío de los 5 folds,
  no el puntaje de cada fold, así que no afirmamos que ganó en cada partición).
* Contra el azar: M1 tiene una PR-AUC 2,8 veces su prevalencia y M2, 2,0 veces.
* **Probabilidad conjunta** (éxito **e** internacional = P1 × P2): PR-AUC 0,449 en test con prevalencia 11,6 %, Brier 0,082.
* **Estabilidad en el tiempo (walk-forward):** entrenando con años anteriores y prediciendo el siguiente, M1 da PR-AUC
  0,44 (2020), 0,46 (2021), 0,50 (2022) y 0,44 (2023); siempre más del doble de la prevalencia de ese año.
* **Qué empuja las predicciones (TreeSHAP, que mide cuánto mueve cada variable la predicción):** en M1 (éxito) lo que
  más pesa es la **duración** (0,390), luego el historial de éxito previo del elenco (0,213) y del director (0,199) y la
  hibridación de géneros (0,189). En M2 (internacionalización) pesa más la **exportación previa del director** (0,383),
  casi igual que la del elenco (0,380), y luego la del guionista (0,216). Es decir: para el éxito pesa la duración y el
  historial del equipo; para la internacionalización, el historial de exportación del equipo.
* **Quitamos una variable con fuga:** `has_distinct_orig_title` (si el título tiene un nombre distinto en otro
  idioma) se registra *después* de que la obra se distribuye, así que era información del futuro. Sin ella las
  métricas son algo más bajas que en versiones anteriores del proyecto, pero son honestas.

**Ranking de países por el modelo.** Promediamos las probabilidades de los títulos de cada país en test, las
"encogemos" hacia la media global cuando el país tiene pocos títulos (Empirical Bayes, m0 = 18) y usamos la cota
inferior del 90 % para no premiar países con pocos datos. La probabilidad predicha se correlaciona con la realidad de
test con **Spearman 0,693** (35 países abiertos). El clasificador **no recibe el país**. El **puntaje final** (0-100)
suma además el costo mediano de películas, los usuarios de internet (porque IMDb sobre-representa a países con más
usuarios) y un ajuste por sesgo de IMDb, y deja en 0 a los mercados sin servicio de Netflix; su correlación con la
realidad es **0,614**. El puntaje comparte fuentes con la matriz descriptiva (IMDb y Top 10), así que ambos enfoques son
complementarios, no dos mediciones independientes.

| # | País | Puntaje (0-100) | Títulos en test | Éxito + intl. predicho | Éxito + intl. real |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Corea del Sur | 76,4 | 144 | 20,9 % | 35,4 % |
| 2 | Japón | 74,5 | 571 | 14,4 % | 16,6 % |
| 3 | India | 63,7 | 944 | 7,4 % | 11,2 % |
| 4 | Reino Unido | 61,0 | 361 | 9,2 % | 14,1 % |
| 5 | Turquía | 56,0 | 158 | 7,4 % | 12,7 % |
| 6 | Brasil | 55,4 | 125 | 6,5 % | 8,8 % |
| 7 | Alemania | 55,2 | 340 | 8,2 % | 9,7 % |
| 8 | Francia | 55,0 | 286 | 9,3 % | 13,6 % |

España queda #16 en este ranking (46,9) pese a ser segunda en horas del Top 10: el modelo mide la tasa de éxito por
título, no el volumen de audiencia. Por eso la mantenemos en la segunda línea por horas, no por el modelo.

## 4. Qué producir: propuesta de contenido
Fuente: simulador de la app (`predict_project_live` en `src/investment_ml_model.py`), con los modelos ya
entrenados. Evaluamos el mismo proyecto con tres equipos distintos.

**Proyecto:** serie de crimen y drama, episodios de 50 minutos, presupuesto USD 6 M por temporada, elenco de
varios mercados, sin franquicia previa. Elegimos crimen/drama porque son los géneros insignia de los hubs (Drama en
Corea; Crimen en España, Turquía, Argentina y Dinamarca; `localization_and_genre_matrix.json`).

| Escenario | P(éxito) | P(internacional) | P(ambos) | Veredicto del simulador |
| :--- | :---: | :---: | :---: | :--- |
| A. Equipo con historial internacional | 74,0 % | 91,9 % | 68,0 % | Greenlight prioritario |
| B. Equipo debutante | 35,8 % | 56,3 % | 20,2 % | Co-producción / licencia selectiva |
| C. Autor reconocido + elenco local | 57,3 % | 86,7 % | 49,7 % | Greenlight prioritario |

**Propuesta:** una **serie original coreana de crimen/drama** (hub #1), con un director y guionista que ya hayan
exportado obras, localizada en al menos 4 idiomas desde el estreno (Tendencia 2) y lanzada con el recomendador a los
usuarios con historial afín. Si el equipo es debutante, la probabilidad conjunta cae de 68 % a 20 %: en ese caso
conviene co-producir en un mercado de bajo costo (Brasil, Turquía o Polonia) en vez de financiarla completa.

**Importante:** Corea surge del **análisis de países** (secciones 2 y 3). El simulador **no recibe el país**: solo compara
perfiles de proyecto y de equipo sobre el mismo proyecto. Antes mostraba una línea de "mejor retorno" que terminaba en
Rumania; salía de ordenar países solo por costo (la probabilidad era igual para todos) y se eliminó. La pantalla ahora
dice "no recibe el país".

**Cautela:** las probabilidades del simulador salen de perfiles "tipo" de equipo (no de personas reales) y de un modelo
con poder predictivo moderado; sirven para comparar escenarios entre sí, no como promesa de éxito.

## 5. Cómo asegurar el descubrimiento: el recomendador

Fuente: `recommender_metrics.json`, `recommender_evaluation.md` y `movielens_usage.json`.

**Cómo funciona.** Para cada usuario combina: similitud de contenido (TF-IDF sobre géneros, formato, país,
década, duración, actores y directores, más un TF-IDF aparte de sinopsis; LSA con SVD de 96 dimensiones),
filtrado colaborativo (SVD de 64 dimensiones sobre ratings de MovieLens, extendido a series y títulos sin ratings
promediando sus 12 vecinos más parecidos en el espacio LSA), un grafo de actores (co-protagonistas a 2 saltos) y
un re-ranking con LambdaMART (LightGBM) entrenado con sesiones de otros usuarios. El historial pesa más cuanto más
reciente (decaimiento exponencial) y MMR diversifica la lista final.

**Cómo lo evaluamos.** Leave-one-out temporal con usuarios reales de MovieLens: ocultamos una película que el
usuario calificó bien después de su historial, la sacamos del entrenamiento del filtrado colaborativo y medimos si
aparece en el top 10. **250 sesiones de 160 usuarios distintos**; LambdaMART se entrenó con 155 sesiones de otros
98 usuarios (0 usuarios compartidos). Los objetivos ocultos tienen < 350.000 votos en IMDb (mediana 90.457).

**Qué es "popularidad".** Usamos la definición de la clase: cuántos usuarios distintos de MovieLens calificaron cada
película. La popularidad por votos de IMDb (la que usábamos antes, con 6,4 %) queda solo como referencia histórica.

| Modelo | Recall@10 (nicho, < 350k votos) | NDCG@10 | Recall@10 (catálogo completo) |
| :--- | :---: | :---: | :---: |
| Popularidad MovieLens | **15,2 %** (38/250) | 0,0918 | 5,2 % (13/250) |
| Popularidad IMDb (referencia anterior) | 6,4 % (16/250) | 0,0318 | 0,8 % |
| Solo géneros | 3,2 % | 0,02 | 3,2 % |
| Contenido + grafo | 7,2 % | 0,0403 | 6,8 % |
| **Híbrido + LambdaMART** | **14,4 % (36/250)** | **0,08** | **13,6 % (34/250)** |

* **Nicho (< 350k votos):** el híbrido y la popularidad de MovieLens **empatan**: −0,8 p.p., IC 95 % bootstrap
  pareado de −6,8 a +5,2 p.p. (el intervalo incluye el cero). No podemos decir que el híbrido gane.
* **Catálogo completo:** el híbrido da +8,4 p.p. sobre la popularidad de MovieLens (IC 95 %: +3,2 a +13,6), pero
  **no lo contamos como victoria**: la comparación lo favorece, porque las películas ocultas siempre tienen menos de
  350.000 votos (máximo 322.388) y nunca son de las más votadas, que son justo las que recomienda la popularidad.
  La comparación válida es la de nicho, que da empate.
* **Listas más largas:** en Recall@100 la popularidad gana (50,0 % vs. 33,6 % del híbrido); en Recall@50, 32,4 % vs. 28,8 %.
* **La ventaja a defender es la cobertura:** el híbrido **cubre el 35 % del catálogo evaluado** (34,97 % en el nicho)
  frente al **0,8 %** de la popularidad. Eso importa para que los títulos internacionales nuevos tengan exposición, algo
  que "lo más popular" no hace. Además supera a solo géneros y a contenido + grafo (+7,2 p.p. en el nicho, IC +3,6 a +11,2).
* Contra la popularidad por votos de IMDb (referencia) el híbrido sí gana en el nicho (+8,0 p.p., IC +2,8 a +13,2).

**Cuántos datos de MovieLens usamos.** Todo `ml-latest-small`: 100.836 calificaciones, 610 usuarios y 9.724 películas
calificadas. Pero solo el **8,11 %** de las calificaciones (8.176) cae en el catálogo internacional sin EE. UU. (1.833
películas, 517 usuarios). No descargamos `ml-latest` completo por su tamaño; con más datos habría más sesiones, menos
incertidumbre y quizá otro resultado frente a la popularidad.

**Recomendación:** usar el híbrido para lanzar cada original internacional a los usuarios con historial afín
(misma familia de contenido, mismos actores o usuarios parecidos), por su cobertura y diversidad, y no presentarlo como
"más preciso que lo más popular" en el segmento de nicho.

### Diseño del A/B test (propuesto, no se puede correr sin datos de Netflix)

**Por qué hace falta.** La evaluación offline mide lo que el usuario hizo con el sistema anterior, no lo que haría
con el nuevo. Para saber si el híbrido cambia el comportamiento hay que probarlo con usuarios reales.

* **Hipótesis:** el híbrido mejora la retención y el descubrimiento de títulos internacionales.
* **Grupos:** control = el recomendador actual; tratamiento = el híbrido. Asignación al azar por cuenta, 50/50,
  estratificada por país y antigüedad de la cuenta.
* **Métrica principal:** retención a 60 días.
* **Métricas secundarias:** horas vistas por cuenta y porcentaje de cuentas que ven un título internacional recomendado.
* **Métricas de control** (no tienen que empeorar): tiempo hasta empezar a ver algo, abandonos y diversidad del consumo.
* **Tamaño de muestra — EJEMPLO HIPOTÉTICO** (no tenemos datos de Netflix): con retención base de 90 %, mejora mínima
  a detectar de 0,5 puntos (90,0 % → 90,5 %), 5 % de significancia (bilateral) y 80 % de potencia, la fórmula de dos
  proporciones da **55.252 cuentas por grupo** (unas 55.000).
* **Regla de decisión:** se lanza si la retención mejora con un IC 95 % que no incluye el cero y ninguna métrica de
  control empeora.

## 6. La app

`python run_app.py` levanta una app web (FastAPI + JS) con: catálogo internacional y búsqueda tolerante a errores,
recomendaciones por título y por perfil (aprende de clics, "me gusta" y tiempo de hover), grafo de actores,
ranking de países, portafolio de inversión por presupuesto y un simulador que estima la probabilidad de éxito e
internacionalización de un proyecto con los modelos ML y explica qué factores la empujan (TreeSHAP). El simulador no
recibe el país. El botón **Ampliar** del grafo abre el grafo de actores a pantalla completa; conviene dar "me gusta" a
algún título antes para ver la red personalizada y no la red genérica de ejemplo.

**Para reproducir.** `requirements.txt` fija `scikit-learn==1.7.0`. Las sesiones de evaluación por usuario
(`movielens_eval_sessions.parquet`) **salieron de git** (están en `.gitignore`; siguen en el disco local). Quien clone
el repositorio debe bajar MovieLens `ml-latest-small` y correr `python src/rebuild_directors_countries_and_cf.py --cf-only`.

## 7. Limitaciones

1. **"Regiones" no es audiencia.** `num_regiones` cuenta regiones con título registrado en `title.akas`; mide
   distribución, no cuánta gente lo vio. Las horas del Top 10 sí son audiencia, pero solo cubren desde 2021-07 hasta el corte del
   **2023-10-22** y solo los títulos que entraron al Top 10 semanal de alguna categoría. Además, el cruce Top 10-catálogo
   es por nombre y tiene homónimos: 0,79 % de las horas mal asignadas en el alcance de hubs, 2,65 % sin EE. UU. y 5,89 %
   en todo el catálogo cruzado (Corea sigue primera).
2. **Asociación, no causalidad.** La relación localización-alcance y las tendencias por era son asociaciones. Idiomas
   y regiones salen de la misma fuente (`title.akas`; correlación 0,887) y puede haber confusores no observados.
3. **Sesgo de selección.** Solo vemos obras con >= 100 votos en IMDb (8,39 % de las 311.017 obras 2015-2023). La
   ponderación IPSW corrige parte con variables observables (formato, género, duración), no con calidad ni marketing.
   IMDb además sobre-representa a países con más usuarios de internet; por eso usamos un factor de sesgo por país.
4. **Presupuestos incompletos.** Hay presupuesto real para 27.899 películas, casi ninguna serie; el resto se estima
   con un modelo Ridge entrenado solo en Train. Solo 13 de 57 países tienen la muestra mínima (10 películas en el Top 10 y 10 presupuestos) para calcular la eficiencia
   película contra película; Colombia (12 presupuestos, 2 películas en el Top 10) no la cumple.
5. **Evaluación del recomendador acotada.** MovieLens `ml-latest-small` es un panel chico de usuarios de un sitio de
   recomendación de películas (no de series ni de Netflix); solo el 8,11 % de sus calificaciones cae en el catálogo
   internacional y no se usó `ml-latest` completo. Las sesiones de evaluación tienen objetivos con < 350k votos
   (descubrimiento), y 250 sesiones dan intervalos anchos (por ejemplo, −6,8 a +5,2 p.p. contra la popularidad de
   MovieLens en el nicho). Faltan datos de visualización reales de Netflix para validarlo.
6. **Modelos ML con poder predictivo moderado.** Sirven para ordenar proyectos y países, no para garantizar éxitos;
   la mejora de LightGBM sobre la Regresión Logística es chica (en M1 empatan en PR-AUC de test). El puntaje final
   de países correlaciona 0,614 con la realidad (la probabilidad predicha sola, 0,693).
7. **Heurísticas de negocio.** La clasificación de hubs (umbrales de títulos, horas y lift) y los pesos del
   optimizador de portafolio de la app son reglas definidas por nosotros, no aprendidas de datos.
8. **Datos que faltarían para decidir mejor:** costos reales de producción y licencias de Netflix, horas vistas
   completas por título (no solo Top 10), retención de suscriptores por país y datos de "What We Watched" completos.
