# 🎬 Guía Sencilla y Completa del Proyecto: Netflix International Analytics (`v14.1`)

Este documento explica **de principio a fin y en palabras simples** cómo está armado todo el proyecto, qué hace cada archivo, cómo funcionan sus modelos de Machine Learning `v14.1` (**`100% Internacional sin EE. UU.` + `99.425` Orígenes Verificados + Dataset de `27.899` Presupuestos Reales CPI-2024 + `5-Fold CV` + IDs canónicos `nconst` con Guionistas + `IPSW` + Cotas de Fréchet-Kolmogorov + `Empirical Bayes LCB`**), su recomendador internacional (**`39.608` obras no-US con Proyección Colaborativa al `100%` y `LightGBM LambdaMART`**), y su **interfaz minimalista centrada en títulos internacionales e Inversión Global en 4 sub-vistas**.

> 📐 **¿Buscás el detalle matemático profundo, el dataset empírico de presupuestos reales, fórmulas, `5-Fold Stratified CV`, `Walk-Forward`, tablas comparativas `XGBoost` vs. `LightGBM` vs. `Random Forest` vs. `Regresión Logística`, anonimización `Country-Blind`, `TreeSHAP` y curvas `PR-AUC`?** Consultá **[`MODELOS_IA_Y_METRICAS_DETALLADAS.md`](MODELOS_IA_Y_METRICAS_DETALLADAS.md)**.
> 📊 **¿Buscás el Análisis Exploratorio de Datos (EDA) exhaustivo (cascada poblacional, presupuestos reales CPI-2024, cuantiles `p1..p99`, leyes de potencia Pareto, taxonomía de faltantes `MCAR/MAR/MNAR`, colisiones de homónimos y catálogo de figuras *Storytelling with Data* a 300 DPI)?** Consultá **[`DOCUMENTACION_EDA_EXHAUSTIVO.md`](DOCUMENTACION_EDA_EXHAUSTIVO.md)**.

---

## 1. ¿Cuál es el objetivo del proyecto? (En pocas palabras)

Netflix enfrenta dos grandes decisiones estratégicas fuera de Hollywood:
1. **Negocio e Inversión Internacional con Presupuestos Reales Verificados y Absorción Industrial CAPEX:** Producir en EE. UU. cuesta una mediana de **USD 22 millones** (en dólares constantes de 2024) y el mercado doméstico estadounidense ya está saturado. Excluyendo el catálogo estadounidense (incluidas ~`8.000` obras de Hollywood camufladas por doblaje en `title.akas`) e integrando **`27.899` presupuestos reales de producción** (`Wikidata SPARQL`, `TMDB API` y dumps públicos `TMDB-IMDb` deflactados por inflación `CPI-U 2024`), decidimos con evidencia empírica **en qué país abierto abrir el próximo estudio propio** (*Escenario A*: ej. Corea del Sur, España), **dónde co-producir en mercados maduros**, **dónde adquirir licencias económicas de "Joyas Low-Cost"** (`< USD 5M`, *Escenario B*) respetando la capacidad física de absorción industrial de cada país, **qué mercados están restringidos regulatoriamente** (`CN`, `RU`, `IR`) y **cuánto aporta causalmente localizar una obra a varios idiomas**.
2. **Producto e Inteligencia Artificial Híbrida 100% Internacional (Sin EE. UU.):** Sobre un universo activo verificado de **`39.608` películas y series internacionales** (`0` obras de EE. UU.), un carrusel numerado **`Top 10 Películas Internacionales Más Exitosas`** (*El viaje de Chihiro*, *Ciudad de Dios*, *La vida es bella*, *Parásitos*, *El secreto de sus ojos*, etc.) y una red de **`45.356` actores internacionales**, construimos una **plataforma web estilo Netflix** que fusiona **Filtrado Colaborativo de Usuarios Humanos Reales (`MovieLens`, 64 dimensiones proyectadas al 100% desde `1.776` películas internacionales puras)** + **Dual TF-IDF L2** + **Embeddings Semánticos (`SVD 96d`)** + **Re-Ranking `LightGBM LambdaMART`** y recuerda tus perfiles en `SQLite`.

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

### A. País Productor Verdadero (`99.425` Orígenes Oficiales, Sin `XWW` ni Hollywood Camuflado) y `27.899` Presupuestos Reales
* Nuestro motor de desambiguación cruza `99.425` países productores oficiales verificados (`verified_production_countries.parquet` + `4.539` títulos oficiales TMDB API en español), `originalTitle` e idioma original, dejando **`0` códigos `XWW`**, **`0` películas o series estadounidenses camufladas** y **`99,14%` de directores canónicos (`131.743` obras)** en `catalogo_internacional_master.parquet` (`83.836` obras no-US documentadas en el Paso 5 de la Cascada Waterfall).
* **Fin del presupuesto inventado (`src/fetch_empirical_budgets.py`):** Consolidamos **`27.899` presupuestos de producción reales verificados** desde **Wikidata SPARQL (`P2130`)**, **TMDB Official REST API** y **HuggingFace Open TMDB-IMDb Parquet Dumps**, con conversión multi-moneda explícita y deflactación a **USD constantes de 2024 (`US BLS CPI-U`)**. Esto audita **`5.820` películas internacionales comerciales genuinas ($\ge \text{USD } 100\text{k}$)** en `57` mercados (corrigiendo el costo mediano de India a **`USD 4,21M`**, Corea del Sur **`USD 9,29M`**, Japón **`USD 6,51M`**, España **`USD 5,67M`**) y aporta **`2.666` presupuestos reales verificados** directamente al corpus ML `2015–2023`.

### B. Realismo Geopolítico, Paridad de Costos y Absorción Industrial CAPEX (`stage4_hubs_decision.py` & `business_service.py`)
* **Control Regulatorio SVOD:** Jurisdicciones bloqueadas o sancionadas (**China `CN`, Rusia `RU`, Irán `IR`**) se clasifican explícitamente como *Mercado Restringido* y quedan **excluidas del Optimizador de CAPEX**.
* **Escala Industrial Mínima y Topes de Absorción CAPEX:** Un *Tier 1 Global Hub* exige escala industrial comprobada y tracción real en Netflix Top 10 (evitando proponer estudios permanentes en micro-mercados como Islandia), y el optimizador CAPEX limita cada asignación a la capacidad anual real de absorción industrial de cada país (`~11%` de su volumen decenal) con rendimientos marginales decrecientes.

### C. Inferencia Causal Pre-Tratamiento y Sensibilidad 2021–2024 (`causal_and_genre_analytics.py`)
* Emparejando obras localizadas ($\ge 4$ idiomas) vs. no localizadas únicamente sobre variables **anteriores al estreno**, aislamos **`+12,25 regiones extra` de efecto causal puro (`t = 46,91`, `p < 0,0001`)**, con estabilidad **`Spearman ρ = 0,934`** en `2021–2024`.

---

## 4. Cómo Funciona la IA Recomendadora Híbrida `v14.1` (`100% Internacional sin EE. UU.`)

1. **Catálogo 100% Internacional (`39.608` obras, `0` EE. UU.) + Proyección Colaborativa `100%` + `LambdaMART`:**
   * Excluimos por completo las producciones estadounidenses tanto de los ítems recomendables como de los historiales de sesión MovieLens y de toda la API web (`Hero`, `Top 10 Películas Internacionales Más Exitosas`, carruseles, scroll infinito, Mi Lista y buscador bilingüe).
   * Los factores colaborativos humanos `SVD 64d` de **`1.776` películas internacionales puras de MovieLens** se proyectan por `k-NN` semántico a las **`39.608` películas y series internacionales**, combinados con decaimiento temporal exponencial ($e^{-\lambda \Delta t}$) y re-ranking **`LightGBM LambdaMART`** entrenado sobre `190` sesiones humanas disjuntas.
2. **Evaluación *Leave-One-Out* Temporal sobre 250 Usuarios Humanos Reales (`1.776` películas internacionales @ `K=10`):**
   * **Popularidad Global Internacional:** `Recall@10 = 0,80%` | `NDCG@10 = 0,0024`
   * **Solo Géneros:** `Recall@10 = 3,20%` | `NDCG@10 = 0,0200`
   * **Solo Contenido + Grafo Actores 2-Hop:** `Recall@10 = 6,80%` | `NDCG@10 = 0,0366`
   * **Híbrido Completo `v14.1` (Internacional + CF 100% + LambdaMART + Grafo):** **`Recall@10 = 12,80%` (`16,0x` vs. Popularidad y `4,0x` vs. Géneros)**, **`NDCG@10 = 0,0782`**, **`Recall@100 = 33,60%`** y **`Cobertura = 34,40%`**.

---

## 5. Pipeline Dual de Machine Learning `v14.1` (`Sin EE. UU.` + `Presupuestos Reales` + `Country-Blind`)

1. **Predicción Ex-Ante Sin Fuga sobre Producciones Internacionales (`src/investment_ml_model.py`):**
   * **Corpus 100% Internacional (`35.967` obras `2015–2023`, `0` EE. UU.):** Particionado estratificadamente en `25.176` `Train` (`70%`), `5.395` `Validation` (`15%`) y `5.396` `Test` (`15%`), con corrección de supervivencia **`IPSW`** (`300.226` obras en Etapa-0).
   * **Presupuestos Reales CPI-2024 sin Constantes Inventadas:** Utiliza el presupuesto real verificado de `empirical_movie_budgets.parquet` (`2.666` obras; `1.852` en `Train`) y ajusta exclusivamente en `Train` un regresor empírico `Ridge` *Country-Blind* sobre esos `1.852` presupuestos reales para obras sin presupuesto divulgado o series de TV.
   * **Talento Canónico `nconst` + Guionistas (`writers`) + Simulador con Cotas de Fréchet-Kolmogorov:** Rescata **`2.899` proyectos internacionales con director debutante** (`1 de cada 4`) y garantiza en vivo que la probabilidad de éxito global conjunto jamás supere a sus probabilidades marginales ($P(Y_1 \land Y_2) \le \min(P_1, P_2)$).
   * **Campeones Unificados + `Isotonic OOF` + `Empirical Bayes LCB`:** `LightGBM` en Éxito (`5-Fold = 0,4306 ± 0,0165`, `Val PR-AUC = 0,4234`, **`Test PR-AUC = 0,4281` [`2,69x` vs. azar]**, `Brier = 0,1115`) y `LightGBM` en Internacionalización (`5-Fold = 0,7157 ± 0,0030`, `Val PR-AUC = 0,7137`, **`Test PR-AUC = 0,7153` [`2,01x` vs. azar]**, `ROC-AUC = 0,8045`), mejor generalización a países nuevos (`GroupKFold PR-AUC = 0,3767` vs `0,3749`, Log-Loss `0,3878` vs `0,3914`) y ranking de inversión por país con **`Spearman ρ = 0,675`** frente a éxitos reales en `Test` (**#1 Corea del Sur `82,96`**).
2. **Interfaz Minimalista Centrada en Títulos e Inversión Global en 4 Sub-Vistas (`web/`):**
   * **Home Internacional Depurado:** Sin barra de filtros superflua debajo del Hero, encabezada por el ranking numerado `1..10` de **Top 10 Películas Internacionales Más Exitosas** en español.
   * **Inversión Global Sin Sobrecarga Visual:** Organizada en 4 pestañas ejecutivas (`Resumen y Mercados`, `Portafolio CAPEX`, `Simulador y Modelos ML`, `Causalidad y Depuración`), tabla compacta Top-12 con conmutador de columnas técnicas y animación táctil al ejecutar predicciones ML.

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
