# 🧠 Arquitectura Matemática, Presupuestos Reales, Pipeline ML Internacional y Métricas Auditadas (`v14.0`)

Este documento técnico detalla **con profundidad de Ciencia de Datos Senior** la formulación matemática, el enfoque **100% Internacional (exclusión estricta de EE. UU. `domestic_region != 'US'`)**, el dataset consolidado de **`27.887` presupuestos de producción reales (`empirical_movie_budgets.parquet`, CPI-2024)**, la validación cruzada estratificada **`5-Fold K-Fold CV`**, la corrección de sesgo de supervivencia **`IPSW` (Heckman Etapa-0)**, la indexación canónica por **`nconst`** con rescate de *cold-start* vía **Guionistas (`writers`)**, la recalibración **`IsotonicRegression` Out-of-Fold + `Stacking`**, la agregación jerárquica **`Empirical Bayes (m0=18) + 90% LCB`** y el recomendador internacional con **`LightGBM LambdaMART` + Proyección Colaborativa al `100%` del catálogo**:

1. **PARTE I — Sistema Recomendador Híbrido Internacional `v14.0` (`src/stage5_recommender.py`):** Opera **exclusivamente sobre cine y series internacionales fuera de EE. UU. (`42.280` obras, `0` títulos US)**, fusionando **Filtrado Colaborativo Real (`MovieLens 64d`, `4.272` películas ancla no-US) proyectado al `100%` del catálogo internacional** + **Decaimiento Temporal Exponencial ($e^{-\lambda \Delta t}$)** + **Re-Ranker Supervisado `LightGBM LambdaMART`** + **Dual TF-IDF L2 + SVD 96d + Grafo de `49.128` Actores 2-Hop + Bandit `UCB1`**.
2. **PARTE II — Pipeline Dual de Machine Learning `v14.0` (`src/investment_ml_model.py` & `src/fetch_empirical_budgets.py`):**
   * **Corpus 100% Internacional (`36.105` obras `2015–2023`, `123` países, `0` EE. UU.) & Dataset de `27.887` Presupuestos Reales CPI-2024:** Integra presupuestos verificados de **Wikidata SPARQL (`P2130`)**, **TMDB Official REST API** y **Open TMDB-IMDb Parquet Dumps** (`3.451` obras con presupuesto real en `2015–2023`; `2.397` en `Train`), entrenando exclusivamente en `Train` un regresor empírico `Ridge` *Country-Blind* sobre esos `2.397` presupuestos reales para obras sin presupuesto público (cero constantes inventadas, cero indicador de faltante y cero fuga MNAR).
   * **Anonimización `Country-Blind` Estricta + Talento Canónico `nconst` + Guionistas (`writers`):** Ningún identificador ni prior indexado por país entra en $X$; `99,14%` de directores y `93,39%` de guionistas indexados por `nm...` rescatan `2.995` proyectos de directores debutantes en `Train`.
   * **Campeones Unificados + `Isotonic OOF` + `Stacking` + `Motor 3 (EB-LCB)`:** `XGBoost` (Éxito: `Val PR-AUC = 0,5567` | `Test PR-AUC = 0,4836`) y `LightGBM` (Internacionalización: `Val PR-AUC = 0,8211` | `Test PR-AUC = 0,8062`) con **`TreeSHAP` C++ nativo** unificado 1:1 con el simulador en vivo, y ranking de países internacionales con **`Spearman ρ = 0,674`** en `Test`.
3. **PARTE III — Interfaz Minimalista Centrada en Títulos y Visualización *Storytelling with Data* (`web/`, `src/swd_style.py`, `src/swd_ml_figures.py` & `server.py`).**

> 📊 **¿Buscás el Análisis Exploratorio de Datos (EDA) completo previo al modelado (cascada poblacional, auditoría de los `27.887` presupuestos reales, colisiones de homónimos, taxonomía `MCAR/MAR/MNAR`, cuantiles `p1..p99`, leyes de potencia Pareto e inferencia causal `CEM`)?** Consultá **[`DOCUMENTACION_EDA_EXHAUSTIVO.md`](DOCUMENTACION_EDA_EXHAUSTIVO.md)**.

---

## Mapa General de Modelos en el Sistema (`v14.0` — 100% Internacional sin EE. UU.)

```mermaid
flowchart TD
    subgraph DATA["Fuentes Internacionales Auditadas 1:1 (Sin EE. UU. + 27.887 Presupuestos Reales CPI-2024)"]
        D1["IMDb Basics, Ratings, Crew (Directors & Writers nconst) & Principals (Excl. US)"]
        D2["IMDb title.akas (País Productor Desambiguado, 0% XWW, 123 Países No-US)"]
        D3["Dataset Presupuestos Reales (Wikidata SPARQL P2130 + TMDB API + Open Dumps -> USD 2024 CPI)"]
        D4["Netflix Top 10 Oficial + ITU Internet + Corrección Sesgo IMDb/ITU"]
        D5["MovieLens GroupLens Internacional (4.272 Películas Ancla No-US)"]
    end

    subgraph B2C["PARTE I: Recomendador Híbrido Internacional v14.0 (42.280 Obras No-US)"]
        R1["Dual TF-IDF L2 + SVD Semántico 96d + Grafo 49.128 Actores Internacionales (2-Hop)"]
        R2["CF MovieLens 64d (4.272 Anclas No-US) + Proyección k-NN Cold-Start al 100%"]
        R3["Decaimiento Exponencial Temporal exp(-λΔt) + Re-Ranker LightGBM LambdaMART"]
        R4["Diversificación MMR + Contextual Bandit UCB1 (Recall@10 = 6,25%, 3,57x vs Popularidad)"]
        R1 & R2 --> R3 --> R4
    end

    subgraph B2B["PARTE II: Pipeline ML Country-Blind v14.0 (36.105 Obras No-US • Split 70/15/15 + 5-Fold CV)"]
        P0["Etapa-0 IPSW (300.185 obras) + PreReleaseHistoricalEncoder Country-Blind Puro<br/>Presupuestos Reales CPI-2024 (2.397 en Train) + Regresor Ridge en Train + Pitch SVD 10d"]
        M2["Modelo 2: Internacionalización Ex-Ante<br/>Campeón: LightGBM IPSW+Isotonic (5-Fold = 0.8135±0.0042 | Val = 0.8211 | Test PR-AUC = 0.8062)"]
        M1["Modelo 1 + Stacking Classifier Chain: Éxito Ex-Ante<br/>Campeón Unificado: XGBoost IPSW+Isotonic (5-Fold = 0.5195±0.0122 | Val = 0.5567 | Test PR-AUC = 0.4836)"]
        M3["Motor 3: Empirical Bayes Shrinkage (m0=18) + 90% LCB + Curva Hill (0-100, Sin Tope 98.5)<br/>TreeSHAP C++ Nativo Unificado + Spearman ρ = 0.674 vs. Realidad en Test"]
        P0 --> M2 & M1
        M2 -->|P2 Out-of-Fold| M1
        M1 & M2 --> M3
    end

    DATA --> B2C
    DATA --> B2B
```

---

# PARTE I: Sistema Recomendador Híbrido Internacional `v14.0` (`Sin EE. UU.` + `CF 100%` + `LambdaMART`)

El motor recomendador ([src/stage5_recommender.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/stage5_recommender.py) + [src/actor_graph.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/actor_graph.py)) indexa **`42.280` películas y series internacionales** (`domestic_region != 'US'`, `0` obras estadounidenses) sobre una red de **`49.128` actores internacionales**, resolviendo cada consulta en **`< 5 ms`**.

## 1. Arquitectura y Mejoras `v14.0` del Recomendador Internacional

1. **Exclusión Estricta de Hollywood en Todo el Ecosistema (`0` Títulos US):**
   * Se filtran estrictamente las obras con `domestic_region IN ('US', 'UNKNOWN', 'XWW', 'XWG')` tanto en el índice del recomendador (`recommender_v14_intl_500.pkl`), el grafo bipartito de co-actuación (`actor_graph_v14_intl.pkl`), los embeddings colaborativos y sesiones humanas de MovieLens (`src/rebuild_directors_countries_and_cf.py`), el CLI (`recomendar.py`) y todos los endpoints de catálogo/búsqueda/carruseles en [server.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/server.py).
2. **Proyección Colaborativa Cold-Start al `100%` del Catálogo Internacional (`cf_projected_matrix` $\in \mathbb{R}^{42.280 \times 64}$):**
   * Los vectores nativos `SVD 64d` extraídos de sesiones internacionales de MovieLens cubren **`4.272` largometrajes no-US (`10,1%`)**.
   * Las restantes **`38.008` obras internacionales (incluyendo el `100%` de las series `tvSeries`/`tvMiniSeries` y el cine regional reciente)** se proyectan al espacio colaborativo humano mediante **k-NN Coseno ponderado ($K=12$, pesos $w_{ij}^2$)** sobre las `4.272` anclas en `LSA 96d`, ponderado por `cf_confidence`.
3. **Decaimiento Temporal Exponencial ($e^{-\lambda \Delta t}$, $\lambda = 0,24$) y Re-Ranking Supervisado `LightGBM LambdaMART`:**
   * Entrena `LGBMRanker(objective="lambdarank", metric="ndcg")` sobre `12` features candidato-usuario utilizando exclusivamente las **`172` sesiones humanas internacionales disjuntas** de los `400` usuarios de evaluación (`0%` fuga de usuarios ni de ítems target).

## 2. Métricas Auditadas del Recomendador `v14.0` (`400` Usuarios Humanos Reales en Cine Internacional)

Evaluado en [src/evaluate_recommender.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/evaluate_recommender.py) bajo protocolo **Zero-Leakage Temporal Leave-One-Out** sobre **`400` usuarios reales** frente a **`4.272` películas internacionales candidatas** (azar en `Top 10` $= 0,234\%$):

| Arquitectura Evaluada (100% Internacional sin EE. UU.) | `Recall@10` (Hit Rate) | `NDCG@10` (Calidad de Orden) | `MAP / PR-AUC` Global | `Recall@50` | `Recall@100` | Diversidad Intra-Lista (`ILD`) | Cobertura de Catálogo (`@10`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline: Popularidad Global Internacional** | 1,75% | 0,0061 | 0,00964 | 10,75% | 17,75% | 62,1% | 0,28% |
| **2. Baseline: Solo Géneros** | 2,00% | 0,0092 | 0,00958 | 6,50% | 8,00% | 7,1% | 21,44% |
| **3. Intermedio: Contenido Dual TF-IDF + SVD + Grafo 2-Hop** | 3,75% | 0,0197 | 0,02036 | 11,50% | 19,00% | 28,4% | 27,32% |
| **4. Campeón `v14.0`: Internacional CF 100% + LambdaMART + Grafo** | **6,25%** | **0,0366** | **0,03747** | **18,25%** | **27,50%** | **56,8%** | **26,24% (`42.280` obras CF 100%)** |

* **`3,57x` más `Recall@10` y `6,0x` más `NDCG@10`** que el ranking por Popularidad Global Internacional, y **`3,13x` más `Recall@10`** que un recomendador por géneros, con **`93,7x` más cobertura de catálogo** (`26,24%` vs `0,28%`).
* En exploración amplia (`Recall@100`), recupera el **`27,50%`** de las películas internacionales favoritas futuras reales de los usuarios evaluados.

![Curva PR-AUC Recomendador Usuarios](output/figures/9_curva_pr_auc_recomendador_usuarios.png)

---

# PARTE II: Pipeline Dual de Machine Learning `v14.0`, Presupuestos Reales y Motor de Inversión

Implementado en [src/fetch_empirical_budgets.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/fetch_empirical_budgets.py) y [src/investment_ml_model.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/investment_ml_model.py), entrena y evalúa exclusivamente sobre **producciones internacionales fuera de EE. UU. (`36.105` obras `2015–2023` en `123` países)**.

## Etapa 1: Dataset de Presupuestos Reales (`27.887` Obras), Targets Ex-Ante, `IPSW` y Cero Fuga

1. **Integración del Dataset Empírico de Presupuestos Reales (`output/parquet/empirical_movie_budgets.parquet`):**
   Para erradicar cálculos arbitrarios ("sacados de la nada") sin introducir fuga de popularidad, [src/fetch_empirical_budgets.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/fetch_empirical_budgets.py) consolida **3 fuentes públicas verificadas** unidas por `tconst` canónico y deflactadas a **USD Constantes de 2024 (`US BLS CPI-U`)**:
   * **Wikidata Official SPARQL API (`wdt:P345` + `p:P2130` + unidad monetaria explícita):** `7.419` obras con conversión exacta desde `USD`, `EUR`, `GBP`, `INR`, `JPY`, `KRW`, `CAD`, `AUD`, `BRL`, `ARS`, `MXN`, `NOK`, `SEK`, `DKK`, `PLN`, `RUB`, `CNY`, `HKD` y `TRY`.
   * **TMDB Official REST API (`TMDBClient`):** `259` producciones internacionales de alta relevancia verificadas contra el endpoint oficial `/movie/{id}`.
   * **HuggingFace Open TMDB-IMDb Parquet Dumps (`HenryWaltson/TMDB-IMDB-Movies-Dataset` + `ada-datadruids/full_tmdb_movies_dataset`):** `> 26.400` presupuestos públicos, con filtro automático de higiene cambiaria para países de moneda local de alta denominación (`IN`, `JP`, `KR`, `ID`, etc.) cuando editores comunitarios cargaron moneda local en vez de USD.
   * **Señal Predictiva Monótona Verificada (`3.451` obras no-US `2015–2023` con presupuesto real; `2.397` en `Train`):**
     * `< USD 1,5M`: **`17,3%` éxito** | **`33,1%` exportación internacional**
     * `USD 1,5M – 6M`: **`23,7%` éxito** | **`57,4%` exportación internacional**
     * `USD 6M – 20M`: **`41,2%` éxito** | **`85,2%` exportación internacional**
     * `>= USD 20M`: **`60,5%` éxito** | **`97,3%` exportación internacional**
   * **Integración Sin Fuga MNAR en `PreReleaseHistoricalEncoder`:** Cuando una obra declara presupuesto real verificado, se utiliza `real_budget_usd2024_m` directo; para obras sin presupuesto público o series de TV, un regresor `Ridge(alpha=15.0)` **100% Country-Blind** entrenado **únicamente sobre los `2.397` presupuestos reales de `Train`** predice $\ln(1 + \text{presupuesto})$ a partir de género, metraje, formato, franquicia/IP y experiencia canónica de director/guionista/elenco, acompañado del ratio `budget_vs_genre_empirical_ratio` (**`0` constantes inventadas y `0` indicadores de faltante**).
2. **Normalización por Exposición de Cohorte (`36.105` obras internacionales `2015–2023`, `0` EE. UU.):**
   * $Y_{\text{success}, i}$ (`Prevalencia = 20,05%`) y $Y_{\text{intl}, i}$ (`Prevalencia = 43,61%`) ajustan el umbral de masa crítica por la ventana de exposición $A_t = \max(1,5;\; 2024,5 - \text{startYear}_i)$, bloqueando las 11 variables post-estreno y eliminando `startYear` crudo de $X$.
3. **Anonimización `Country-Blind` Pura + `IPSW` (`300.185` obras Etapa-0) + Talento Canónico (`nconst`):**
   * En modo `anonymize_country=True`, **ninguna feature consulta `domestic_region`** (ni dummies ni priors por país): los priors históricos se calculan exclusivamente a nivel global por género, garantizando distribución invariante ante países nunca vistos.
   * De los `11.616` proyectos en `Train` con director debutante, **`2.995` (`25,8%`, > 1 de cada 4) son rescatados por el historial real ex-ante de su Guionista (`writer nconst`)**.

| Partición Estratificada (Sin EE. UU.) | Proporción | Filas | Prevalencia `y_success` (M1) | Prevalencia `y_intl` (M2) | Rol Estricto |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`Train`** | **70,0%** | `25.273` | `20,05%` | `43,61%` | Ajuste de `Pipelines`, regresor `Ridge` sobre `2.397` presupuestos reales, `5-Fold CV`, `IPSW` e `Isotonic OOF`. |
| **`Validation`** | **15,0%** | `5.416` | `20,01%` | `43,65%` | Verificación de outliers, comparación de familias y umbrales óptimos $\tau^*$. |
| **`Test` (Reservado)** | **15,0%** | `5.416` | `20,05%` | `43,59%` | Evaluación final única y contraste empírico de inversión por país. |

---

## Etapa 2: Diagnóstico y Tratamiento de Outliers (Únicamente sobre `Train 70%`, `N = 25.273`)

| Variable Numérica (en `Train`) | Nulos (`Train`) | Mín / Mediana / Máx | Cotas IQR (`Train`) | Outliers IQR (%) | Diagnóstico de Naturaleza | Estrategia Aplicada en `Pipeline` |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **`runtimeMinutes`** | `1.654` | `1,0` / `95,0` / `1.611,0` | `[32,0 ; 160,0]` | `1.514` (`6,41%`) | **Error de Carga / Registro:** Cortos o temporadas completas mal cargadas en IMDb. | `< 20m` o `> 300m` $\to$ `NaN` + Mediana con indicador + Winsorización IQR + `RobustScaler`. |
| **`est_budget_usd2024_m`** | `0` | `0,02` / `2,72` / `330,0` | `[-4,74 ; 11,33]` | `1.918` (`7,59%`) | **Presupuesto Empírico Real CPI-2024:** `2.397` reales verificados en Train + `Ridge` Country-Blind. | Conservar extremo real + Winsorización `p99.5` + `log1p` + `RobustScaler`. |
| **`dir_prior_titles`** | `0` | `0,0` / `1,0` / `89,0` | `[-4,5 ; 7,5]` | `1.615` (`6,39%`) | **Extremo Real de Carrera (`director nconst`):** Directores internacionales prolíficos. | Conservar fila + Winsorización `p99.5` + `log1p` + `RobustScaler`. |
| **`wri_prior_titles`** | `0` | `0,0` / `1,0` / `148,0` | `[-4,5 ; 7,5]` | `2.238` (`8,86%`) | **Extremo Real de Guion (`writer nconst`):** Showrunners y guionistas prolíficos. | Conservar fila + Winsorización `p99.5` + `log1p` + `RobustScaler`. |
| **`cast_graph_degree_prior`** | `0` | `0,0` / `9,0` / `215,0` | `[-45,0 ; 75,0]` | `1.316` (`5,21%`) | **Extremo Real de Red (`actor nconst`):** Actores puente conectados (`< startYear`). | Conservar fila + Winsorización `p99.5` + `log1p` + `RobustScaler`. |
| **`dir + wri prior rates`** | `11.616` | `0,006` / `0,103` / `0,846` | `[0,00 ; 0,45]` | `0` (`0,00%`) | **Cold-Start Parcial:** `2.995` directores debutantes rescatados por historial del Guionista. | Rescate por `wri_prior_succ_rate` + Indicador Debut + `Pitch SVD 10d`. |

* **Ablación en `Validation (15%, N = 5.416)` (`LogisticRegression L2`):** El tratamiento diferenciado mejora **`PR-AUC` en `+1,77 pp` (`0,5255 → 0,5432`)**, **`ROC-AUC` de `0,7921` a `0,8056`**, **`F1` de `0,5293` a `0,5439`** y reduce **`Log-Loss` de `0,4055` a `0,3966`**.

![Diagnóstico y Tratamiento de Outliers en Train](output/figures/4_analisis_y_tratamiento_outliers_train.png)

---

## Etapa 3: `Stratified 5-Fold CV` (`Train 70%`), Recalibración `Isotonic OOF` y `Validation (15%)`

### 3.1. Modelo 1: Predicción de Éxito Internacional (`Base = 0,2001`)

| Familia / Algoritmo (`Country-Blind` v14 sin EE. UU.) | **`5-Fold CV PR-AUC` ($\mu \pm \sigma$)** | `ROC-AUC` (Val) ↑ | **`PR-AUC` (Val) ↑** | `F1-Score` ↑ | `Precision` ↑ | `Recall` ↑ | `Log-Loss` ↓ | `Brier` ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. **Regresión Logística (L2)** *(Baseline Lineal)* | `0,4975 ± 0,0146` | 0,8056 | 0,5432 | 0,5439 | 0,4932 | 0,6061 | 0,3966 | 0,1241 |
| 2. **Decision Tree (CART)** *(Árbol Individual)* | `0,4374 ± 0,0086` | 0,7792 | 0,4795 | 0,5152 | 0,4548 | 0,5941 | 0,4169 | 0,1311 |
| 3. **Random Forest (220 Árboles)** *(Bagging)* | `0,5074 ± 0,0167` | 0,8105 | 0,5394 | 0,5381 | 0,4671 | **0,6347** | 0,3916 | 0,1227 |
| 4. **🏆 XGBoost (IPSW + Cost GBDT)** *(Campeón M1)* | **`0,5195 ± 0,0122`** | **0,8178** | **0,5567** | **0,5498** | 0,5179 | 0,5858 | **0,3855** | **0,1205** |
| 5. **LightGBM (IPSW + Cost Leaf-Wise)** *(GBDT)* | **`0,5211 ± 0,0114`** | 0,8151 | 0,5456 | 0,5423 | **0,5557** | 0,5295 | 0,3892 | 0,1219 |

### 3.2. Modelo 2: Predicción de Internacionalización (`Base = 0,4365`)

| Familia / Algoritmo (`Country-Blind` v14 sin EE. UU.) | **`5-Fold CV PR-AUC` ($\mu \pm \sigma$)** | `ROC-AUC` (Val) ↑ | **`PR-AUC` (Val) ↑** | `F1-Score` ↑ | `Precision` ↑ | `Recall` ↑ | `Log-Loss` ↓ | `Brier` ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. **Regresión Logística (L2)** *(Baseline Lineal)* | `0,8013 ± 0,0029` | 0,8294 | 0,8150 | 0,7227 | 0,6847 | 0,7652 | 0,4943 | 0,1636 |
| 2. **Decision Tree (CART)** *(Árbol Individual)* | `0,7716 ± 0,0036` | 0,8071 | 0,7782 | 0,7050 | 0,6999 | 0,7102 | 0,5195 | 0,1731 |
| 3. **Random Forest (220 Árboles)** *(Bagging)* | `0,8049 ± 0,0039` | 0,8301 | 0,8119 | 0,7238 | 0,6660 | **0,7927** | 0,4900 | 0,1625 |
| 4. **XGBoost (IPSW + Cost GBDT)** *(Depth-Wise)* | `0,8121 ± 0,0039` | 0,8372 | 0,8181 | 0,7282 | **0,7024** | 0,7559 | 0,4836 | 0,1597 |
| 5. **🏆 LightGBM (IPSW + Cost Leaf-Wise)** *(Campeón M2)* | **`0,8135 ± 0,0042`** | **0,8393** | **0,8211** | **0,7287** | 0,6927 | 0,7686 | **0,4801** | **0,1591** |

![Barras Comparativas de Modelos en Validation](output/figures/5_comparacion_modelos_barras_metricas.png)

![Curvas ROC y Precision-Recall Superpuestas en Validation](output/figures/6_curvas_roc_y_pr_validation.png)

---

## Etapa 4: Evaluación Única en `Test (15%)`, `Walk-Forward`, `GroupKFold` y `Motor 3 (EB-LCB)`

### 4.1. Métricas Finales en `Test (15%, N = 5.416)` con Campeones 100% Unificados (`Test == Simulador == TreeSHAP`)

| Tarea y Campeón Unificado (`v14.0` Internacional) | `ROC-AUC` (Test) | **`PR-AUC` (Test)** | Lift `PR-AUC` vs. Azar | `F1-Score` | `Precision` | `Recall` | `Log-Loss` | `Brier Score` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Modelo 1 (Éxito) — `XGBoost IPSW + Isotonic`** | **0,7900** | **0,4836** | **2,41x** *(vs 0,2005)* | **0,5004** | **0,4701** | **0,5350** | **0,4130** | **0,1299** |
| **Modelo 2 (Internacional) — `LightGBM IPSW + Isotonic`** | **0,8314** | **0,8062** | **1,85x** *(vs 0,4359)* | **0,7174** | **0,6921** | **0,7446** | **0,4936** | **0,1643** |

* **Impulsores Exactos `TreeSHAP` C++ Nativos en `Test` (100% libres de país):**
  * **Modelo 1 (`XGBoost` nativo):** `Duración (min)` (`0,3224`), `Tasa Éxito Previa Elenco` (`0,2709`), `Tasa Éxito Previa Director` (`0,2453`), `Hibridación de Géneros` (`0,1840`), **`Tasa Éxito Previa Guionista` (`0,1744`, #5 global)**, `Formato Película` (`0,0928`), `Semántica Pitch SVD` (`0,0869`), `Tasa Exportación Director` (`0,0849`), `Tamaño Reparto Principal` (`0,0683`), **`Intensidad de Capital Real vs. Género` (`0,0655`)**.
  * **Modelo 2 (`LightGBM` nativo):** `Tasa Exportación Elenco` (`0,6479`), `Tasa Exportación Director` (`0,3956`), **`Tasa Exportación Guionista` (`0,2279`, #3 global)**, `Hibridación de Géneros` (`0,2206`), `Duración (min)` (`0,1362`), `Semántica Pitch SVD` (`0,1036`), **`Título Original en Idioma Nativo` (`0,0815`)**.

### 4.2. Validación Temporal `Walk-Forward` (`2020–2023`) y `GroupKFold` en Países Nuevos

| Ventana de Entrenamiento (Sin EE. UU.) | Año Futuro Evaluado | Obras `Train` | Obras `Test` | `PR-AUC` Modelo 1 (Éxito) | `ROC-AUC` M1 | `PR-AUC` Modelo 2 (Intl) | `ROC-AUC` M2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2015–2019` | **`2020`** | 17.819 | 3.426 | **0,5086** | 0,7990 | **0,8140** | 0,8280 |
| `2015–2020` | **`2021`** | 21.245 | 4.273 | **0,5263** | 0,7692 | **0,8239** | 0,8235 |
| `2015–2021` | **`2022`** | 25.518 | 5.428 | **0,5661** | 0,7743 | **0,8932** | 0,8188 |
| `2015–2022` | **`2023`** | 30.946 | 5.159 | **0,4564** | 0,7654 | **0,8764** | 0,8423 |

* **Ablación `Country-Blind` Puro en Países Nunca Vistos (`GroupKFold`, `K=5`):** Reduce la brecha de sobreajuste un **`-10,6%`** (`0,1714 → 0,1532`), mejora el **`PR-AUC` en países nuevos (`0,4836 → 0,4859`)** y reduce significativamente el **`Log-Loss` de `0,4290` a `0,4190`**.
* **Stacking Classifier Chain + Isotonic OOF:** Reduce el `Joint Brier Score` en `Validation` de `0,09525` a **`0,09508`**.

![Matrices de Confusión y Calibración en Test](output/figures/7_matrices_confusion_y_calibracion_test.png)

---

### 4.3. Motor 3 (`v14.0`): Contracción Jerárquica `Empirical Bayes (m0 = 18) + 90% LCB` con Costos Reales CPI-2024

Para cada país internacional abierto $c$ con $N_c \ge 25$ obras en `Test` (`26` polos abiertos evaluados), aplicamos **Contracción Jerárquica Empirical Bayes ($m_0 = 18$)** hacia la mediana inter-país $\mu_0$ (evitando que el mega-volumen de un solo mercado distorsione el prior) y tomamos la **Cota Inferior de Confianza al 90% (`LCB`)**:
$$\hat{\mu}_{c,\text{EB}} = \frac{N_c\,\bar{S}_{c,\text{Top30\%}} + m_0\,\mu_{0,\text{Top30\%}}}{N_c + m_0}, \qquad \text{LCB}_c = \hat{\mu}_{c,\text{EB}} - 1,28\,\sqrt{\frac{\hat{\sigma}_{c}^2 + 0,015}{N_c + m_0}}$$
Luego ponderamos la utilidad $U_c$ por eficiencia de costos reales medianos en USD constantes de 2024 (`7.731` películas auditadas en `country_financials_and_bias.parquet`), corrección de sesgo IMDb/ITU, escala conectada y filtro regulatorio SVOD (`0` para `CN`, `RU`, `IR`), proyectándola con una **curva suave de Hill** $\text{Score}_c \in (0, 100)$ sin empates artificiales.

* **Correlación Fuera de Muestra con la Realidad en `Test`:** **`Spearman ρ = 0,674`** en media global por país (**`Spearman ρ = 0,672`** en el *Top 30% Slate* seleccionado).

| Ranking ML | País Recomendado | Obras en `Test (15%)` | Costo Real Mediano (`USD 2024`) | Score Hill EB-LCB (`0–100`) | Éxito + Intl Predicho (`EB` Media) | **Éxito + Intl REAL en `Test` (Media)** | **Éxito + Intl REAL en `Test` (*Top 30%*)** | **Horas Reales Netflix Top 10 en `Test`** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **#1** | **IN - India** | 1.513 | USD 9,82M | **84,03** | `23,07%` | **`25,05%`** | **`56,61%`** | **3.333,4 M h** |
| **#2** | **JP - Japón** | 1.071 | USD 4,12M | **79,26** | `19,37%` | **`17,55%`** | **`37,89%`** | **492,0 M h** |
| **#3** | **KR - Corea del Sur** | 82 | USD 7,19M | **74,49** | `21,71%` | **`30,49%`** | **`60,00%`** | **3.193,0 M h** |
| **#4** | **TR - Turquía** | 156 | USD 5,12M | **67,06** | `12,42%` | **`18,59%`** | **`42,55%`** | **34,2 M h** |
| **#5** | **AR - Argentina** | 115 | USD 4,36M | **64,61** | `13,07%` | **`20,87%`** | **`45,71%`** | **410,1 M h** |
| **#6** | **DE - Alemania** | 496 | USD 3,97M | **64,29** | `11,54%` | **`9,07%`** | **`20,81%`** | **545,4 M h** |
| **#7** | **BR - Brasil** | 214 | USD 4,45M | **64,17** | `9,70%` | **`7,48%`** | **`18,46%`** | 0,0 M h |
| **#8** | **FR - Francia** | 210 | USD 7,73M | **62,82** | `12,80%` | **`12,86%`** *(error 0,06 pp)* | **`28,57%`** | **118,5 M h** |
| **#9** | **IT - Italia** | 118 | USD 5,14M | **60,11** | `10,66%` | **`11,86%`** | **`33,33%`** | **19,9 M h** |
| **#10** | **HK - Hong Kong** | 25 | USD 4,30M | **59,50** | `13,17%` | **`20,00%`** | **`62,50%`** | 0,0 M h |

![Contraste Países Recomendados vs Realidad en Test](output/figures/8_contraste_inversion_paises_test_vs_realidad.png)

---

# PARTE III: Arquitectura de Interfaz Minimalista Centrada en Títulos Internacionales (`v14.0`)

La interfaz ([web/index.html](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/web/index.html), [web/css/netflix.css](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/web/css/netflix.css), [web/js/app.js](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/web/js/app.js), [web/js/ui_helpers.js](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/web/js/ui_helpers.js) y [server.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/server.py)) aplica **divulgación progresiva (*Progressive Disclosure*)** exclusivamente sobre obras internacionales (`0` títulos de EE. UU.):
* **Foco en Títulos Internacionales:** Hero cinematográfico limpio, título siempre visible en reposo al pie de cada póster (`.card-resting-scrim`), hover depurado y pósters SVG editoriales centrados en el título.
* **Complejidad Bajo Demanda (`<details class="minimal-drawer">`):** Los bloques analíticos avanzados —incluyendo el **Simulador Greenlight `v14.0`** calibrado con **presupuestos reales CPI-2024**, selector independiente de **Guionista (`writers`)**, **Director (`nconst`)**, **Franquicia/IP** y barras **`TreeSHAP`** en vivo— permanecen plegados hasta que el usuario los abre.

---

## Reproducibilidad Completa desde Consola

```powershell
# 1. Consolidar dataset empírico de 27.887 presupuestos reales CPI-2024 (Wikidata SPARQL + TMDB API + Open Dumps):
python src/fetch_empirical_budgets.py

# 2. Reconstruir factores colaborativos MovieLens internacionales (sin EE. UU.) y evaluar Recomendador v14.0:
python src/evaluate_recommender.py

# 3. Re-entrenar Pipeline ML Internacional v14.0 (Sin EE. UU. + Presupuestos Reales + 5-Fold CV + IPSW + TreeSHAP):
python src/investment_ml_model.py

# 4. Regenerar las 9 visualizaciones estáticas a 300 DPI + Dashboard HTML (Storytelling with Data):
python src/generar_graficos.py
python src/swd_ml_figures.py

# 5. Ejecutar las 11 pruebas unitarias y de integración:
python -m unittest discover -s tests -v
```
