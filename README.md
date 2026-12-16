# 🎬 Netflix International Streaming, Non-US Hybrid Recommender & Empirical-Budget ML Platform (`v14.1`)

![Tests Passing](https://github.com/simoncanorio/netflix/actions/workflows/ci.yml/badge.svg)

**Proyecto Estratégico de Ciencia de Datos, Machine Learning Supervisado (`100% Internacional Depurado sin EE. UU.` + `27.899 Presupuestos Reales CPI-2024` + `5-Fold CV` + `IPSW` + `EB-LCB`), Econometría Causal y Learning-to-Rank (`LambdaMART`) — Taller 2 (Universidad Austral)**

Plataforma web minimalista dedicada 100% al cine y series internacionales y pipeline reproducible diseñado para responder con rigor estadístico, económico e IA en tiempo real dos desafíos centrales:
1. **Pipeline Dual de Machine Learning `v14.1` (`100% Internacional sin Hollywood Camuflado`, `Presupuestos Reales CPI-2024` & `Country-Blind`):** *Dos clasificadores supervisados sin fuga entrenados exclusivamente sobre **`35.967` producciones internacionales verificadas (`0` títulos de EE. UU.)** tras depurar `99.425` orígenes oficiales de producción (`verified_production_countries.parquet`) e integrados con **`27.899` presupuestos reales de producción** (`Wikidata SPARQL P2130` + `TMDB Official API` + `Open TMDB-IMDb Dumps`, deflactados a USD constantes de 2024 vía `US BLS CPI-U`), `LightGBM IPSW+Isotonic` para Éxito (`Test PR-AUC = 0,4281`, **`2,69x` vs. azar**, `Brier = 0,1115`) y `LightGBM IPSW+Isotonic` para Internacionalización (`Test PR-AUC = 0,7153`, **`2,01x` vs. azar**, `ROC-AUC = 0,8045`), simulador en vivo con **cotas axiomáticas de Fréchet-Kolmogorov**, `TreeSHAP` C++ nativo y Motor 3 por país mediante **`Empirical Bayes (m0=18) + 90% LCB`** (**`Spearman ρ = 0,675`** en `Test`, #1 Corea del Sur `82,96`).*
2. **IA Recomendadora Híbrida `v14.1` (`100% Internacional sin EE. UU.` + `CF 100%` + `LightGBM LambdaMART`):** *Recomendaciones en `< 5 ms` dedicadas 100% al catálogo internacional verificado fuera de EE. UU. (**`39.608` películas y series**, `0` títulos de Hollywood ni series US dobladas), proyectando el Filtrado Colaborativo `MovieLens SVD 64d` (`1.776` películas ancla puras no-US) al `100%` del catálogo internacional con decaimiento temporal exponencial ($e^{-\lambda \Delta t}$) y re-ranking supervisado `LambdaMART` (**`Recall@10 = 12,80%`**, **`16,0x`** vs. popularidad y **`4,0x`** vs. géneros sobre 250 usuarios humanos reales).*

👉 **[Leer la Guía Sencilla del Sistema (`DOCUMENTACION_SISTEMA_NETFLIX.md`)](DOCUMENTACION_SISTEMA_NETFLIX.md)**
👉 **[Leer la Documentación Técnica Exhaustiva del EDA (`DOCUMENTACION_EDA_EXHAUSTIVO.md`)](DOCUMENTACION_EDA_EXHAUSTIVO.md)**
👉 **[Leer el Documento Técnico Detallado de Modelos ML v14.1, Presupuestos Reales, 5-Fold CV, IPSW, LambdaMART y TreeSHAP (`MODELOS_IA_Y_METRICAS_DETALLADAS.md`)](MODELOS_IA_Y_METRICAS_DETALLADAS.md)**

---

## 🚀 Ejecución Rápida (Arranque Instantáneo)

```bash
pip install -r requirements.txt
python run_app.py
```

Abrí en tu navegador: **`http://127.0.0.1:8000`** *(Interfaz minimalista 100% internacional centrada en títulos; los módulos técnicos se despliegan bajo demanda y el debugger de Grafo & Bandit se abre con **`Ctrl + D`**).*

---

## 🏆 Fortalezas Metodológicas, ML y de Diseño (`v14.1`)

* **💰 Dataset Empírico de Presupuestos Reales y Orígenes Oficiales (`src/fetch_empirical_budgets.py`):** Consolida **`27.899` presupuestos reales verificados** en USD constantes de 2024 (`Wikidata SPARQL P2130` multi-moneda + `TMDB Official API` + `Open TMDB-IMDb Parquet Dumps`) junto con **`99.425` países productores verificados (`verified_production_countries.parquet`)**, eliminando ~`8.000` obras de Hollywood mal atribuidas por doblaje regional en `title.akas` (corrigiendo el costo mediano real de India a **`USD 4,21M`**, Corea del Sur **`USD 9,29M`**, Japón **`USD 6,51M`**, España **`USD 5,67M`**), cruzando **`7.077` obras internacionales** en el catálogo maestro (`77` países), **`5.820` películas comerciales ($\ge \text{USD } 100\text{k}$)** en `57` mercados auditados y **`2.666` obras internacionales `2015–2023`** en ML.
* **🌍 Enfoque 100% Internacional (Documentado en la Cascada de Depuración + Top 10 Internacional):** La cascada Waterfall explicita el **Paso 5 (`83.836` obras internacionales tras excluir `49.051` obras US)**. Tanto el recomendador (`39.608` obras, grafo de `45.356` actores, carrusel numerado **`Top 10 Películas Internacionales Más Exitosas`** con *El secreto de sus ojos*, *Parásitos*, *El viaje de Chihiro*, *Ciudad de Dios*, *La vida es bella*, etc.) como el pipeline ML (`35.967` obras `2015–2023`, `25.176` Train / `5.395` Val / `5.396` Test) operan con **`0` obras estadounidenses**.
* **🧠 Pipeline Dual ML `v14.1` (`Country-Blind` + Cotas de Fréchet-Kolmogorov + Optimizador CAPEX con Absorción Industrial):** Rescata `2.899` proyectos de directores debutantes usando el guionista (`title.crew`), garantiza coherencia probabilística estricta en el simulador en vivo ($P(\text{Éxito} \land \text{Intl}) \le \min(P_1, P_2)$), impone topes físicos de absorción industrial por país en el portafolio CAPEX y alcanza **`Spearman ρ = 0,675`** contra éxitos internacionales reales en `Test`.
* **✨ Rediseño Minimalista en 4 Sub-Vistas y *Storytelling with Data*:** Home limpio sin barra de filtros superfluos, pestaña **`Inversión Global`** organizada en 4 vistas enfocadas (`Resumen y Mercados`, `Portafolio CAPEX`, `Simulador y Modelos ML`, `Causalidad y Depuración`) con animación de carga en predicción ML, y las 9 figuras estáticas a `300 DPI` bajo la metodología de Cole Nussbaumer Knaflic (`src/swd_style.py`, `src/swd_ml_figures.py`).
* **🔒 Calidad de Producción y 11 Tests CI:** Escritura atómica Thread-Safe (`TMDB_CACHE_LOCK`), sesiones SQLite LRU y **11 pruebas automáticas** unitarias e integrales en `tests/test_netflix_system.py`.
