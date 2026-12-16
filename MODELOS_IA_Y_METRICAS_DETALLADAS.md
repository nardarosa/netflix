# 🧠 Arquitectura Matemática, Presupuestos Reales, Pipeline ML Internacional y Métricas Auditadas (`v14.1`)

Este documento técnico detalla **con profundidad de Ciencia de Datos Senior** la formulación matemática, el enfoque **100% Internacional Depurado (`99.425` orígenes oficiales verificados, `0` obras de EE. UU. ni Hollywood camuflado)**, el dataset consolidado de **`27.899` presupuestos de producción reales (`empirical_movie_budgets.parquet`, CPI-2024)**, la validación cruzada estratificada **`5-Fold K-Fold CV`**, la corrección de sesgo de supervivencia **`IPSW` (Heckman Etapa-0)**, la indexación canónica por **`nconst`** con rescate de *cold-start* vía **Guionistas (`writers`)**, las **cotas axiomáticas de Fréchet-Kolmogorov** en inferencia conjunta, la recalibración **`IsotonicRegression` Out-of-Fold + `Stacking`**, la agregación jerárquica **`Empirical Bayes (m0=18) + 90% LCB`** y el recomendador internacional con **`LightGBM LambdaMART` + Proyección Colaborativa al `100%` del catálogo**:

1. **PARTE I — Sistema Recomendador Híbrido Internacional `v14.1` (`src/stage5_recommender.py`):** Opera **exclusivamente sobre cine y series internacionales verificadas fuera de EE. UU. (`39.608` obras, `0` títulos US)**, fusionando **Filtrado Colaborativo Real (`MovieLens 64d`, `1.776` películas ancla puras no-US) proyectado al `100%` del catálogo internacional** + **Decaimiento Temporal Exponencial ($e^{-\lambda \Delta t}$)** + **Re-Ranker Supervisado `LightGBM LambdaMART`** + **Dual TF-IDF L2 + SVD 96d + Grafo de `45.356` Actores 2-Hop + Bandit `UCB1`**.
2. **PARTE II — Pipeline Dual de Machine Learning `v14.1` (`src/investment_ml_model.py` & `src/fetch_empirical_budgets.py`):**
   * **Corpus 100% Internacional (`35.967` obras `2015–2023`, `0` EE. UU.) & Dataset de `27.899` Presupuestos Reales CPI-2024:** Integra presupuestos verificados de **Wikidata SPARQL (`P2130`)**, **TMDB Official REST API** y **Open TMDB-IMDb Parquet Dumps** (`2.666` obras con presupuesto real en `2015–2023`; `1.852` en `Train`), entrenando exclusivamente en `Train` un regresor empírico `Ridge` *Country-Blind* sobre esos `1.852` presupuestos reales para obras sin presupuesto público (cero constantes inventadas, cero indicador de faltante y cero fuga MNAR).
   * **Anonimización `Country-Blind` Estricta + Talento Canónico `nconst` + Guionistas (`writers`):** Ningún identificador ni prior indexado por país entra en $X$; `99,14%` de directores y `93,39%` de guionistas indexados por `nm...` rescatan `2.899` proyectos de directores debutantes en `Train`.
   * **Campeones Unificados + `Isotonic OOF` + Cotas de Fréchet-Kolmogorov + `Motor 3 (EB-LCB)`:** `LightGBM` en Éxito (`Val PR-AUC = 0,4234` | **`Test PR-AUC = 0,4281` [`2,69x` vs. azar]**, `Brier = 0,1115`) y `LightGBM` en Internacionalización (`Val PR-AUC = 0,7137` | **`Test PR-AUC = 0,7153` [`2,01x` vs. azar]**, `ROC-AUC = 0,8045`) con **`TreeSHAP` C++ nativo** unificado 1:1 con el simulador en vivo, y ranking de países internacionales con **`Spearman ρ = 0,675`** en `Test` (**#1 Corea del Sur `82,96`**).
3. **PARTE III — Interfaz Minimalista Centrada en Títulos Internacionales, 4 Sub-Vistas en Inversión Global y Visualización *Storytelling with Data* (`web/`, `src/swd_style.py`, `src/swd_ml_figures.py` & `server.py`).**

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

# PARTE I: Sistema Recomendador Híbrido Internacional `v14.1` (`Sin EE. UU.` + `CF 100%` + `LambdaMART`)

El motor recomendador ([src/stage5_recommender.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/stage5_recommender.py) + [src/actor_graph.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/actor_graph.py)) indexa **`39.608` películas y series internacionales verificadas** (`domestic_region != 'US'`, `0` obras estadounidenses ni Hollywood camuflado) sobre una red de **`45.356` actores internacionales**, resolviendo cada consulta en **`< 5 ms`**.

## 1. Arquitectura y Mejoras `v14.1` del Recomendador Internacional

1. **Exclusión Estricta de Hollywood en Todo el Ecosistema (`0` Títulos US, `99.425` Orígenes Oficiales):**
   * Mediante `output/parquet/verified_production_countries.parquet` (`99.425` orígenes oficiales de producción combinando `TMDB-IMDb` + `TMDB Official API` en `4.539` obras), se depuran ~`8.000` películas y series estadounidenses que `title.akas` había etiquetado erróneamente en `IN` o `JP` por doblajes regionales, garantizando `0` obras US en el recomendador (`recommender_v14_intl_500.pkl`), el grafo (`actor_graph_v14_intl.pkl`), sesiones MovieLens y todos los endpoints de [server.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/server.py).
2. **Proyección Colaborativa Cold-Start al `100%` del Catálogo Internacional (`cf_projected_matrix` $\in \mathbb{R}^{39.608 \times 64}$):**
   * Los vectores nativos `SVD 64d` extraídos de sesiones puras no-US de MovieLens cubren **`1.776` largometrajes internacionales (`4,5%`)**, proyectándose a las restantes **`37.832` películas y series internacionales** mediante **k-NN Coseno ponderado ($K=12$, pesos $w_{ij}^2$)** sobre `LSA 96d`.
3. **Decaimiento Temporal Exponencial ($e^{-\lambda \Delta t}$, $\lambda = 0,24$) y Re-Ranking Supervisado `LightGBM LambdaMART`:**
   * Entrena `LGBMRanker(objective="lambdarank", metric="ndcg")` sobre `12` features candidato-usuario utilizando exclusivamente las **`190` sesiones humanas internacionales disjuntas** de los `250` usuarios de evaluación (`0%` fuga de usuarios ni de ítems target).

## 2. Métricas Auditadas del Recomendador `v14.1` (`250` Usuarios Humanos Reales en Cine Internacional Puro)

Evaluado en [src/evaluate_recommender.py](file:///c:/Users/user/Documents/Austral/Segundo%20A%C3%B1o/Taller_2/Netflix/src/evaluate_recommender.py) bajo protocolo **Zero-Leakage Temporal Leave-One-Out** sobre **`250` usuarios reales** frente a **`1.776` películas internacionales puras** (azar en `Top 10` $= 0,563\%$):

| Arquitectura Evaluada (100% Internacional Puro sin EE. UU.) | `Recall@10` (Hit Rate) | `NDCG@10` (Calidad de Orden) | `Recall@100` | Diversidad Intra-Lista (`ILD`) | Cobertura de Catálogo (`@10`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline: Popularidad Global Internacional** | 0,80% | 0,0024 | 37,20% | 69,3% | 0,56% |
| **2. Baseline: Solo Géneros** | 3,20% | 0,0200 | 10,80% | 6,4% | 29,67% |
| **3. Intermedio: Contenido Dual TF-IDF + SVD + Grafo 2-Hop** | 6,80% | 0,0366 | 20,80% | 34,8% | 36,99% |
| **4. Campeón `v14.1`: Internacional CF 100% + LambdaMART + Grafo** | **12,80%** | **0,0782** | **33,60%** | **58,6%** | **34,40% (`39.608` obras CF 100%)** |

* **`16,0x` más `Recall@10` y `32,6x` más `NDCG@10`** que el ranking por Popularidad Global Internacional, y **`4,0x` más `Recall@10`** que un recomendador por géneros, con **`61,4x` más cobertura de catálogo** (`34,40%` vs `0,56%`).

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
| **`Train`** | **70,0%** | `25.176` | `16,20%` | `35,82%` | Ajuste de `Pipelines`, regresor `Ridge` sobre `1.852` presupuestos reales, `5-Fold CV`, `IPSW` e `Isotonic OOF`. |
| **`Validation`** | **15,0%** | `5.395` | `16,33%` | `35,89%` | Verificación de outliers, comparación de familias y umbrales óptimos $\tau^*$. |
| **`Test` (Reservado)** | **15,0%** | `5.396` | `15,90%` | `35,67%` | Evaluación final única y contraste empírico de inversión por país. |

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

### 3.1. Modelo 1: Predicción de Éxito Internacional (`Base = 0,1633`)

| Familia / Algoritmo (`Country-Blind` v14.1 sin EE. UU.) | **`5-Fold CV PR-AUC` ($\mu \pm \sigma$)** | `ROC-AUC` (Val) ↑ | **`PR-AUC` (Val) ↑** | `F1-Score` ↑ | `Precision` ↑ | `Recall` ↑ | `Log-Loss` ↓ | `Brier` ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. **Regresión Logística (L2)** *(Baseline Lineal)* | `0,4081 ± 0,0222` | 0,7760 | 0,4209 | 0,4671 | **0,3894** | 0,5834 | 0,3752 | 0,1156 |
| 2. **Decision Tree (CART)** *(Árbol Individual)* | `0,3547 ± 0,0131` | 0,7301 | 0,3413 | 0,4240 | 0,3278 | 0,6005 | 0,3975 | 0,1224 |
| 3. **Random Forest (220 Árboles)** *(Bagging)* | `0,4218 ± 0,0181` | 0,7678 | 0,4004 | 0,4576 | 0,3759 | 0,5846 | 0,3776 | 0,1161 |
| 4. **XGBoost (IPSW + Cost GBDT)** *(Depth-Wise)* | **`0,4310 ± 0,0203`** | **0,7796** | 0,4232 | **0,4696** | 0,3727 | 0,6345 | 0,3745 | 0,1146 |
| 5. **🏆 LightGBM (IPSW + Cost Leaf-Wise)** *(Campeón M1)* | **`0,4306 ± 0,0165`** | 0,7785 | **0,4234** | 0,4663 | 0,3593 | **0,6640** | **0,3731** | **0,1143** |

### 3.2. Modelo 2: Predicción de Internacionalización (`Base = 0,3589`)

| Familia / Algoritmo (`Country-Blind` v14.1 sin EE. UU.) | **`5-Fold CV PR-AUC` ($\mu \pm \sigma$)** | `ROC-AUC` (Val) ↑ | **`PR-AUC` (Val) ↑** | `F1-Score` ↑ | `Precision` ↑ | `Recall` ↑ | `Log-Loss` ↓ | `Brier` ↓ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1. **Regresión Logística (L2)** *(Baseline Lineal)* | `0,7039 ± 0,0042` | 0,8021 | 0,7074 | **0,6643** | **0,6114** | 0,7273 | 0,5112 | 0,1691 |
| 2. **Decision Tree (CART)** *(Árbol Individual)* | `0,6592 ± 0,0074` | 0,7721 | 0,6542 | 0,6338 | 0,5281 | 0,7924 | 0,5396 | 0,1806 |
| 3. **Random Forest (220 Árboles)** *(Bagging)* | `0,7072 ± 0,0078` | 0,7994 | 0,6994 | 0,6557 | 0,5879 | 0,7412 | 0,5134 | 0,1694 |
| 4. **XGBoost (IPSW + Cost GBDT)** *(Depth-Wise)* | `0,7147 ± 0,0037` | **0,8118** | **0,7137** | 0,6637 | 0,5660 | **0,8022** | 0,5033 | **0,1650** |
| 5. **🏆 LightGBM (IPSW + Cost Leaf-Wise)** *(Campeón M2)* | **`0,7157 ± 0,0030`** | **0,8118** | **0,7137** | 0,6631 | 0,5973 | 0,7454 | **0,5009** | 0,1651 |

![Barras Comparativas de Modelos en Validation](output/figures/5_comparacion_modelos_barras_metricas.png)

![Curvas ROC y Precision-Recall Superpuestas en Validation](output/figures/6_curvas_roc_y_pr_validation.png)

---

## Etapa 4: Evaluación Única en `Test (15%)`, Cotas de Fréchet-Kolmogorov, `Walk-Forward` y `Motor 3 (EB-LCB)`

### 4.1. Métricas Finales en `Test (15%, N = 5.396)` con Campeones 100% Unificados (`Test == Simulador == TreeSHAP`)

| Tarea y Campeón Unificado (`v14.1` Internacional Puro) | `ROC-AUC` (Test) | **`PR-AUC` (Test)** | Lift `PR-AUC` vs. Azar | `F1-Score` | `Precision` | `Recall` | `Log-Loss` | `Brier Score` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Modelo 1 (Éxito) — `LightGBM IPSW + Isotonic`** | **0,7828** | **0,4281** | **2,69x** *(vs 0,1590)* | **0,4540** | **0,3464** | **0,6585** | **0,3648** | **0,1115** |
| **Modelo 2 (Internacional) — `LightGBM IPSW + Isotonic`** | **0,8045** | **0,7153** | **2,01x** *(vs 0,3567)* | **0,6539** | **0,5812** | **0,7475** | **0,5047** | **0,1657** |

* **Coherencia Axiomática de Fréchet-Kolmogorov en el Simulador Greenlight en Vivo:**
  * En `predict_project_live()`, los niveles de talento se calibran sobre los cuantiles empíricos suavizados por Laplace en `Train` (`p50`, `p75`, `p92`) y la probabilidad de éxito global conjunto $P(Y_1 = 1 \land Y_2 = 1)$ respeta estrictamente las cotas de Fréchet-Kolmogorov:
    $$\max(0,\; P_1 + P_2 - 1) \le P(Y_1 = 1 \land Y_2 = 1) \le \min(P_1, P_2)$$
    erradicando cualquier violación de monotonicidad entre `Stacking LogisticRegression` y las probabilidades marginales calibradas con `IsotonicRegression`.
* **Impulsores Exactos `TreeSHAP` C++ Nativos en `Test` (100% libres de país):**
  * **Modelo 1 (`LightGBM` nativo):** `Duración (min)` (`0,4235`), `Tasa Éxito Previa Elenco` (`0,2025`), `Tasa Éxito Previa Director` (`0,2020`), `Hibridación de Géneros` (`0,1919`), **`Tasa Éxito Previa Guionista` (`0,1626`, #5 global)**, `Formato Película` (`0,1125`), `Semántica Pitch SVD` (`0,0794`), `Título Original en Idioma Nativo` (`0,0668`).
  * **Modelo 2 (`LightGBM` nativo):** `Tasa Exportación Director` (`0,3904`), `Tasa Exportación Elenco` (`0,3772`), **`Tasa Exportación Guionista` (`0,1937`, #3 global)**, `Hibridación de Géneros` (`0,1928`), `Formato Película` (`0,1570`), **`Título Original en Idioma Nativo` (`0,1545`)**, **`Presupuesto Real CPI-2024 (USD M)` (`0,0647`)**.

### 4.2. Validación Temporal `Walk-Forward` (`2020–2023`) y `GroupKFold` en Países Nuevos

| Ventana de Entrenamiento (Sin EE. UU.) | Año Futuro Evaluado | Obras `Train` | Obras `Test` | `PR-AUC` Modelo 1 (Éxito) | `ROC-AUC` M1 | `PR-AUC` Modelo 2 (Intl) | `ROC-AUC` M2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `2015–2019` | **`2020`** | 18.933 | 3.337 | **0,4397** | 0,7850 | **0,7170** | 0,8004 |
| `2015–2020` | **`2021`** | 22.270 | 3.992 | **0,4663** | 0,7421 | **0,7304** | 0,7895 |
| `2015–2021` | **`2022`** | 26.262 | 4.922 | **0,5068** | 0,7556 | **0,8277** | 0,7807 |
| `2015–2022` | **`2023`** | 31.184 | 4.783 | **0,4512** | 0,7607 | **0,8203** | 0,8129 |

* **Ablación `Country-Blind` Puro en Países Nunca Vistos (`GroupKFold`, `K=5`):** Reduce la brecha de sobreajuste un **`-8,9%`** (`0,2554 → 0,2327`), mejora el **`PR-AUC` en países nuevos (`0,3749 → 0,3767`)** y reduce el **`Log-Loss` de `0,3914` a `0,3878`**.
* **Stacking Classifier Chain + Isotonic OOF:** Reduce el `Joint Brier Score` en `Validation` de `0,08571` a **`0,08547`**.

![Matrices de Confusión y Calibración en Test](output/figures/7_matrices_confusion_y_calibracion_test.png)

---

### 4.3. Motor 3 (`v14.1`): Contracción Jerárquica `Empirical Bayes (m0 = 18) + 90% LCB` con Costos Reales Depurados CPI-2024

Para cada país internacional abierto $c$ con $N_c \ge 25$ obras en `Test`, aplicamos **Contracción Jerárquica Empirical Bayes ($m_0 = 18$)** hacia la mediana inter-país $\mu_0$ y tomamos la **Cota Inferior de Confianza al 90% (`LCB`)**:
$$\hat{\mu}_{c,\text{EB}} = \frac{N_c\,\bar{S}_{c,\text{Top30\%}} + m_0\,\mu_{0,\text{Top30\%}}}{N_c + m_0}, \qquad \text{LCB}_c = \hat{\mu}_{c,\text{EB}} - 1,28\,\sqrt{\frac{\hat{\sigma}_{c}^2 + 0,015}{N_c + m_0}}$$
Luego ponderamos la utilidad $U_c$ por eficiencia de costos reales medianos en USD constantes de 2024 (`5.820` películas comerciales internacionales genuinas auditadas en `country_financials_and_bias.parquet`), corrección de sesgo IMDb/ITU, escala conectada y filtro regulatorio SVOD (`0` para `CN`, `RU`, `IR`), proyectándola con una **curva suave de Hill** $\text{Score}_c \in (0, 100)$.

* **Correlación Fuera de Muestra con la Realidad en `Test`:** **`Spearman ρ = 0,675`** en media global por país (**`Spearman ρ = 0,612`** en el *Top 30% Slate* seleccionado).

| Ranking ML | País Recomendado | Obras en `Test (15%)` | Costo Real Mediano (`USD 2024`) | Score Hill EB-LCB (`0–100`) | Éxito + Intl Predicho (`EB` Media) | **Éxito + Intl REAL en `Test` (Media)** | **Éxito + Intl REAL en `Test` (*Top 30%*)** | **Horas Reales Netflix Top 10 en `Test`** |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **#1** | **KR - Corea del Sur** | 144 | USD 9,29M | **82,96** | `30,09%` | **`35,42%`** | **`72,73%`** | **1.674,7 M h** |
| **#2** | **JP - Japón** | 571 | USD 6,51M | **77,61** | `17,59%` | **`16,64%`** | **`32,56%`** | **52,9 M h** |
| **#3** | **IN - India** | 944 | USD 4,21M | **74,55** | `13,00%` | **`11,23%`** | **`31,34%`** | **156,1 M h** |
| **#4** | **GB - Reino Unido** | 361 | USD 3,50M | **73,05** | `14,36%` | **`14,13%`** *(error 0,23 pp)* | **`38,53%`** | **240,4 M h** |
| **#5** | **TR - Turquía** | 158 | USD 2,96M | **69,04** | `11,65%` | **`12,66%`** | **`37,50%`** | **265,9 M h** |
| **#6** | **DE - Alemania** | 340 | USD 7,29M | **67,56** | `12,88%` | **`9,71%`** | **`24,51%`** | **227,5 M h** |
| **#7** | **BR - Brasil** | 125 | USD 2,87M | **64,66** | `9,36%` | **`8,80%`** | **`23,68%`** | **28,6 M h** |
| **#8** | **RO - Rumania** | 27 | USD 2,01M | **63,48** | `12,61%` | **`7,41%`** | **`22,22%`** | 0,0 M h |
| **#9** | **FR - Francia** | 286 | USD 10,49M | **63,20** | `12,64%` | **`13,64%`** | **`23,26%`** | **125,4 M h** |
| **#10** | **BE - Bélgica** | 64 | USD 7,06M | **62,23** | `13,79%` | **`14,06%`** *(error 0,27 pp)* | **`25,00%`** | **25,0 M h** |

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
