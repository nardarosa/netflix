# 🎬 Guía Sencilla y Completa del Proyecto: Netflix International Analytics (`v14.0`)

Este documento explica **de principio a fin y en palabras simples** cómo está armado todo el proyecto, qué hace cada archivo, cómo funcionan sus modelos de Machine Learning `v14.0` (**`100% Internacional sin EE. UU.` + Dataset de `27.887` Presupuestos Reales CPI-2024 + `5-Fold CV` + IDs canónicos `nconst` con Guionistas + `IPSW` + `Empirical Bayes LCB` + `Isotonic TreeSHAP`**), su recomendador internacional (**`42.280` obras no-US con Proyección Colaborativa al `100%` y `LightGBM LambdaMART`**), y su **interfaz minimalista centrada en los títulos**.

> 📐 **¿Buscás el detalle matemático profundo, el dataset empírico de presupuestos reales, fórmulas, `5-Fold Stratified CV`, `Walk-Forward`, tablas comparativas `XGBoost` vs. `LightGBM` vs. `Random Forest` vs. `Regresión Logística`, anonimización `Country-Blind`, `TreeSHAP` y curvas `PR-AUC`?** Consultá **[`MODELOS_IA_Y_METRICAS_DETALLADAS.md`](MODELOS_IA_Y_METRICAS_DETALLADAS.md)**.
> 📊 **¿Buscás el Análisis Exploratorio de Datos (EDA) exhaustivo (cascada poblacional, presupuestos reales CPI-2024, cuantiles `p1..p99`, leyes de potencia Pareto, taxonomía de faltantes `MCAR/MAR/MNAR`, colisiones de homónimos y catálogo de figuras *Storytelling with Data* a 300 DPI)?** Consultá **[`DOCUMENTACION_EDA_EXHAUSTIVO.md`](DOCUMENTACION_EDA_EXHAUSTIVO.md)**.

---

## 1. ¿Cuál es el objetivo del proyecto? (En pocas palabras)

Netflix enfrenta dos grandes decisiones estratégicas fuera de Hollywood:
1. **Negocio e Inversión Internacional con Presupuestos Reales Verificados:** Producir en EE. UU. cuesta una mediana de **USD 22 millones** (en dólares constantes de 2024) y el mercado doméstico estadounidense ya está saturado. Excluyendo el catálogo estadounidense del modelado predictivo e integrando **`27.887` presupuestos reales de producción** (`Wikidata SPARQL`, `TMDB API` y dumps públicos `TMDB-IMDb` deflactados por inflación `CPI-U 2024`), decidimos con evidencia empírica **en qué país abierto abrir el próximo estudio propio** (*Escenario A*), **dónde co-producir en mercados maduros**, **dónde adquirir licencias económicas de "Joyas Low-Cost"** (`< USD 5M`, *Escenario B*), **qué mercados están restringidos regulatoriamente** (China continental, Rusia o Irán) y **cuánto aporta causalmente localizar una obra a varios idiomas** aislando la fama previa del director.
2. **Producto e Inteligencia Artificial Híbrida 100% Internacional (Sin EE. UU.):** Sobre un universo activo de **`42.280` películas y series internacionales** (`0` obras de EE. UU.) y una red de **`49.128` actores internacionales**, construimos una **plataforma web estilo Netflix** que fusiona **Filtrado Colaborativo de Usuarios Humanos Reales (`MovieLens`, 64 dimensiones proyectadas al 100% desde `4.272` películas internacionales)** + **Dual TF-IDF L2** + **Embeddings Semánticos (`SVD 96d`)** + **Re-Ranking `LightGBM LambdaMART`** y recuerda tus perfiles en `SQLite`.

---

## 2. Mapa Sencillo de Archivos: ¿Qué hace cada uno?

```text
Netflix/
│
├── run_app.py                                  👉 BOTÓN DE ENCENDIDO: Levanta el servidor y abre el navegador.
├── server.py                                   👉 API WEB (FastAPI): Catálogo 100% internacional (sin US), sesiones y caché Thread-Safe.
├── main.py                                     👉 PIPELINE REPRODUCIBLE (7 Etapas): Ejecuta todo el análisis de punta a punta.
├── recomendar.py                               👉 MODO CONSOLA: Consulta recomendaciones internacionales desde la terminal.
├── config.py / leer_datasets.py                👉 CONFIGURACIÓN Y CONECTOR: Rutas y lectura segura de credenciales (.env).
├── Dockerfile / render.yaml / ci.yml           👉 DESPLIEGUE CLOUD & CI: Docker, Render y 11 tests en GitHub Actions.
│
├── data/
│   ├── macro_internet_population_reference.json • Tabla oficial CPI-U (inflación EE.UU.) y usuarios de internet (ITU).
│   ├── tmdb_titles_cache.json                  • Pósters, tráilers y presupuestos API (2.162 obras) con escritura atómica.
│   └── user_sessions.db                        • Base SQLite WAL con caché LRU acotada donde se guardan tus perfiles.
│
├── src/                                        🧠 MÓDULOS DE CIENCIA DE DATOS, ECONOMETRÍA E IA
│   ├── fetch_empirical_budgets.py              • Ingesta de 27.887 presupuestos reales (Wikidata SPARQL + TMDB API + Open Dumps CPI-2024).
│   ├── stage1_ingestion.py                     • Etapa 1: Comprime +40M de filas con DuckDB a Parquet (-87% de peso).
│   ├── stage2_eda_cleaning.py                  • Etapa 2: Joins 1:1, homónimos SQL y Nota Bayesiana.
│   ├── rebuild_directors_countries_and_cf.py   • Inferencia de país productor real (0 XWW), 99.1% directores y CF MovieLens no-US.
│   ├── stage3_history_trends.py                • Etapa 3: Evolución del cine internacional del VHS al Streaming (>=5 regiones).
│   ├── stage4_hubs_decision.py                 • Etapa 4: Hubs Tier 1, Co-Producción Madura, Joyas Low-Cost y Control Regulatorio.
│   ├── stage5_recommender.py                   • Etapa 5: Motor Híbrido v14 Internacional (42.280 obras no-US + CF 100% + LambdaMART).
│   ├── investment_ml_model.py                  • Pipeline Dual ML v14 (Sin EE. UU. + Presupuestos Reales + 5-Fold + Country-Blind + TreeSHAP).
│   ├── actor_graph.py                          • Red Internacional de Talentos: Grafo de 49.128 actores no-US (1-Hop y 2-Hop).
│   ├── audit_budgets_and_bias.py               • Auditoría financiera sobre 7.731 películas reales en USD 2024 (CPI) + sesgo IMDb/ITU.
│   ├── causal_and_genre_analytics.py           • Inferencia Causal Pre-Tratamiento (ATT +15.71 países) y robustez 2021-2024.
│   ├── evaluate_recommender.py                 • Benchmark Zero-Leakage sobre 400 usuarios humanos reales en cine internacional.
│   ├── business_service.py / generar_graficos.py• Servicio dinámico y gráficos PNG/HTML bajo Storytelling with Data.
│   ├── swd_style.py / swd_ml_figures.py        • Tema centralizado y renderizador 300 DPI de las Figuras 1–9 (SWD).
│   └── session_store.py / tmdb_client.py       • Persistencia SQLite LRU e integración TMDB en español.
│
├── tests/test_netflix_system.py                ✅ 11 PRUEBAS AUTOMÁTICAS DE CALIDAD (Datos, Presupuestos Reales, Sin US, API y ML v14)
└── web/                                        🖥️ INTERFAZ MINIMALISTA CENTRADA EN TÍTULOS (index.html, css/netflix.css, js/*.js)
```

---

## 3. Rigor de Datos, Presupuestos Reales, Geopolítica y Econometría Causal

### A. País Productor Verdadero (Sin Sesgo Alfabético ni `XWW`) y Dataset de `27.887` Presupuestos Reales
* Nuestro motor de desambiguación cruza `originalTitle`, idioma original y caché verificada, dejando **`0` códigos `XWW`** y **`99,14%` de directores canónicos (`131.743` obras)** en `catalogo_internacional_master.parquet`.
* **Fin del presupuesto inventado (`src/fetch_empirical_budgets.py`):** Consolidamos **`27.887` presupuestos de producción reales verificados** desde **Wikidata SPARQL (`P2130`)**, **TMDB Official REST API** y **HuggingFace Open TMDB-IMDb Parquet Dumps**, con conversión multi-moneda explícita y deflactación a **USD constantes de 2024 (`US BLS CPI-U`)**. Esto eleva la muestra financiera auditada en `audit_budgets_and_bias.py` de `253` a **`7.731` películas internacionales reales ($\ge \text{USD } 100\text{k}$)** y aporta **`3.451` presupuestos reales verificados** directamente al corpus ML `2015–2023`.

### B. Realismo Geopolítico y Paridad de Costos (`stage4_hubs_decision.py` & `business_service.py`)
* **Control Regulatorio SVOD:** Jurisdicciones bloqueadas o sancionadas (**China `CN`, Rusia `RU`, Irán `IR`**) se clasifican explícitamente como *Mercado Restringido* y quedan **excluidas del Optimizador de CAPEX**.
* **Co-Producción Madura vs. Joya Low-Cost:** Mercados maduros se distinguen de *Joyas Escondidas Low-Cost* genuinas (`< USD 5M` constantes de 2024, como **Rumania `USD 1,69M`, Chile `USD 1,57M`, Serbia `USD 3,69M`, República Checa o Tailandia**).

### C. Inferencia Causal Pre-Tratamiento y Sensibilidad 2021–2024 (`causal_and_genre_analytics.py`)
* Emparejando obras localizadas ($\ge 4$ idiomas) vs. no localizadas únicamente sobre variables **anteriores al estreno**, aislamos **`+15,71 regiones extra` de efecto causal puro (`t = 36,83`, `p < 0,0001`)**, con estabilidad **`Spearman ρ = 0,923`** en `2021–2024`.

---

## 4. Cómo Funciona la IA Recomendadora Híbrida `v14.0` (`100% Internacional sin EE. UU.`)

1. **Catálogo 100% Internacional (`42.280` obras, `0` EE. UU.) + Proyección Colaborativa `100%` + `LambdaMART`:**
   * Excluimos por completo las producciones estadounidenses tanto de los ítems recomendables como de los historiales de sesión MovieLens y de la API web (`Hero`, carruseles, *moods*, scroll infinito y buscador).
   * Los factores colaborativos humanos `SVD 64d` de **`4.272` películas internacionales de MovieLens** se proyectan por `k-NN` semántico a las **`42.280` películas y series internacionales**, combinados con decaimiento temporal exponencial ($e^{-\lambda \Delta t}$) y re-ranking **`LightGBM LambdaMART`** entrenado sobre `172` sesiones humanas disjuntas.
2. **Evaluación *Leave-One-Out* Temporal sobre 400 Usuarios Humanos Reales (`4.272` películas internacionales @ `K=10`):**
   * **Popularidad Global Internacional:** `Recall@10 = 1,75%` | `NDCG@10 = 0,0061` | `Cobertura = 0,28%`
   * **Solo Géneros:** `Recall@10 = 2,00%` | `NDCG@10 = 0,0092` | `Cobertura = 21,44%`
   * **Solo Contenido + Grafo Actores 2-Hop:** `Recall@10 = 3,75%` | `NDCG@10 = 0,0197` | `Cobertura = 27,32%`
   * **Híbrido Completo `v14.0` (Internacional + CF 100% + LambdaMART + Grafo):** **`Recall@10 = 6,25%` (`3,57x` vs. Popularidad y `3,13x` vs. Géneros)**, **`NDCG@10 = 0,0366` (`6,0x` vs. Popularidad)**, **`Recall@100 = 27,50%`** y **`93,7x` más cobertura** que Popularidad (`26,24%`).

---

## 5. Pipeline Dual de Machine Learning `v14.0` (`Sin EE. UU.` + `Presupuestos Reales` + `Country-Blind`)

1. **Predicción Ex-Ante Sin Fuga sobre Producciones Internacionales (`src/investment_ml_model.py`):**
   * **Corpus 100% Internacional (`36.105` obras `2015–2023`, `123` países, `0` EE. UU.):** Particionado estratificadamente en `25.273` `Train` (`70%`), `5.416` `Validation` (`15%`) y `5.416` `Test` (`15%`), con corrección de supervivencia **`IPSW`** (`300.185` obras en Etapa-0).
   * **Presupuestos Reales CPI-2024 sin Constantes Inventadas:** Utiliza el presupuesto real verificado de `empirical_movie_budgets.parquet` (`3.451` obras; `2.397` en `Train`) y ajusta exclusivamente en `Train` un regresor empírico `Ridge` *Country-Blind* sobre esos `2.397` presupuestos reales para obras sin presupuesto divulgado o series de TV (cero fuga por indicador de faltante).
   * **Talento Canónico `nconst` + Guionistas (`writers`):** Rescata **`2.995` proyectos internacionales con director debutante** (`1 de cada 4`).
   * **Campeones Unificados + `Isotonic OOF` + `Empirical Bayes LCB`:** `XGBoost` en Éxito (`5-Fold = 0,5195 ± 0,0122`, `Val PR-AUC = 0,5567`, `Test PR-AUC = 0,4836`) y `LightGBM` en Internacionalización (`5-Fold = 0,8135 ± 0,0042`, `Val PR-AUC = 0,8211`, **`Test PR-AUC = 0,8062`**), mejor generalización a países nuevos (`GroupKFold PR-AUC = 0,4859` vs `0,4836`, `-10,6%` brecha de sobreajuste) y ranking de inversión por país con **`Spearman ρ = 0,674`** frente a éxitos reales en `Test`.
2. **Interfaz Minimalista Centrada en Títulos (`web/`):**
   * **Protagonismo del Título Internacional:** Hero limpio, título siempre visible en reposo en cada póster (`.card-resting-scrim`), hover depurado y divulgación progresiva mediante `<details class="minimal-drawer">`.

---

## 6. Comandos Rápidos

```powershell
# 1. Encender la plataforma web minimalista (http://127.0.0.1:8000 — Debugger técnico oculto con Ctrl+D)
python run_app.py

# 2. Correr las 11 pruebas automáticas de calidad
python -m unittest discover -s tests -v

# 3. Actualizar presupuestos empíricos reales y re-entrenar el pipeline ML v14.0 (100% Internacional sin US)
python src/fetch_empirical_budgets.py
python src/investment_ml_model.py
```
