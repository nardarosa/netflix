# 🎬 Netflix International Streaming, Non-US Hybrid Recommender & Empirical-Budget ML Platform (`v14.0`)

![Tests Passing](https://github.com/simoncanorio/netflix/actions/workflows/ci.yml/badge.svg)

**Proyecto Estratégico de Ciencia de Datos, Machine Learning Supervisado (`100% Internacional sin EE. UU.` + `27.887 Presupuestos Reales CPI-2024` + `5-Fold CV` + `IPSW` + `EB-LCB`), Econometría Causal y Learning-to-Rank (`LambdaMART`) — Taller 2 (Universidad Austral)**

Plataforma web minimalista centrada en títulos internacionales y pipeline reproducible diseñado para responder con rigor estadístico, económico e IA en tiempo real dos desafíos centrales:
1. **Pipeline Dual de Machine Learning `v14.0` (`100% Internacional sin EE. UU.`, `Presupuestos Reales Verificados` & `Country-Blind`):** *Dos clasificadores supervisados sin fuga entrenados exclusivamente sobre **`36.105` producciones internacionales (`0` títulos de EE. UU., `123` países)** e integrados con un dataset consolidado de **`27.887` presupuestos reales de producción** (`Wikidata SPARQL P2130` + `TMDB Official API` + `Open TMDB-IMDb Dumps`, deflactados a USD constantes de 2024 vía `US BLS CPI-U`), `XGBoost IPSW+Isotonic` para Éxito (`Val PR-AUC = 0,5567` | `Test PR-AUC = 0,4836`) y `LightGBM IPSW+Isotonic` para Internacionalización (`Val PR-AUC = 0,8211` | `Test PR-AUC = 0,8062`), enriquecidos con IDs canónicos `nconst` de Directores (`99,1%`) y **Guionistas (`writers`, `93,4%`)**, `TreeSHAP` C++ nativo unificado y Motor 3 por país mediante **`Empirical Bayes (m0=18) + 90% LCB`** (**`Spearman ρ = 0,674`** en `Test`).*
2. **IA Recomendadora Híbrida `v14.0` (`100% Internacional sin EE. UU.` + `CF 100%` + `LightGBM LambdaMART`):** *Recomendaciones en `< 5 ms` dedicadas 100% al catálogo internacional fuera de EE. UU. (**`42.280` películas y series**, `0` títulos de Hollywood), proyectando el Filtrado Colaborativo `MovieLens SVD 64d` (`4.272` películas ancla no-US) al `100%` del catálogo internacional con decaimiento temporal exponencial ($e^{-\lambda \Delta t}$) y re-ranking supervisado `LambdaMART` (**`Recall@10 = 6,25%`**, **`3,57x`** vs. popularidad y **`3,13x`** vs. géneros sobre 400 usuarios humanos reales).*

👉 **[Leer la Guía Sencilla del Sistema (`DOCUMENTACION_SISTEMA_NETFLIX.md`)](DOCUMENTACION_SISTEMA_NETFLIX.md)**
👉 **[Leer la Documentación Técnica Exhaustiva del EDA (`DOCUMENTACION_EDA_EXHAUSTIVO.md`)](DOCUMENTACION_EDA_EXHAUSTIVO.md)**
👉 **[Leer el Documento Técnico Detallado de Modelos ML v14.0, Presupuestos Reales, 5-Fold CV, IPSW, LambdaMART y TreeSHAP (`MODELOS_IA_Y_METRICAS_DETALLADAS.md`)](MODELOS_IA_Y_METRICAS_DETALLADAS.md)**

---

## 🚀 Ejecución Rápida (Arranque Instantáneo)

```bash
pip install -r requirements.txt
python run_app.py
```

Abrí en tu navegador: **`http://127.0.0.1:8000`** *(Interfaz minimalista 100% internacional centrada en títulos; los módulos técnicos se despliegan bajo demanda y el debugger de Grafo & Bandit se abre con **`Ctrl + D`**).*

---

## 🏆 Fortalezas Metodológicas, ML y de Diseño (`v14.0`)

* **💰 Dataset Empírico de Presupuestos Reales (`src/fetch_empirical_budgets.py` $\to$ `empirical_movie_budgets.parquet`):** Consolida **`27.887` presupuestos reales verificados** en USD constantes de 2024 (`Wikidata SPARQL P2130` multi-moneda + `TMDB Official API` + `Open TMDB-IMDb Parquet Dumps` con higiene cambiaria local), cruzando **`9.769` obras internacionales** en el catálogo maestro (`82` países), **`7.731` películas auditadas ($\ge \text{USD } 100\text{k}$)** en finanzas por país y **`3.451` obras internacionales `2015–2023`** en el pipeline ML (con regresor empírico `Ridge` entrenado solo en `Train` para obras sin presupuesto público, cero multiplicadores inventados y cero fuga MNAR).
* **🌍 Enfoque 100% Internacional (Cero Películas/Series de EE. UU.):** Tanto el recomendador (`42.280` obras, grafo de `49.128` actores, carruseles, moods y buscador en `server.py`) como el pipeline ML (`36.105` obras `2015–2023`, `25.273` Train / `5.416` Val / `5.416` Test) excluyen estrictamente `domestic_region == 'US'` para evitar que el volumen doméstico de Hollywood sesgue el descubrimiento y las decisiones de inversión internacional.
* **🧠 Pipeline Dual ML `v14.0` (`Country-Blind` Puro + `5-Fold CV` + `IPSW` + `Writers nconst` + `Isotonic TreeSHAP`):** Rescata `2.995` proyectos de directores debutantes usando el track-record real del guionista (`title.crew`), generaliza mejor en países nunca vistos (`GroupKFold PR-AUC = 0,4859` vs `0,4836` con `-10,6%` menos brecha de sobreajuste) y alcanza **`Spearman ρ = 0,674`** contra éxitos internacionales reales en `Test`.
* **✨ Rediseño Minimalista y Visualización *Storytelling with Data*:** Fuerte jerarquía tipográfica sobre las obras, paneles técnicos bajo demanda (`<details class="minimal-drawer">`) y las 9 figuras estáticas a `300 DPI` + gráficos Plotly refactorizados bajo la metodología de Cole Nussbaumer Knaflic (`src/swd_style.py`, `src/swd_ml_figures.py`, paleta accesible Azul/Ámbar sin rojo+verde, etiquetado directo, lectura en "Z" y *Action Titles*).
* **🔒 Calidad de Producción y 11 Tests CI:** Escritura atómica Thread-Safe (`TMDB_CACHE_LOCK`), sesiones SQLite LRU y **11 pruebas automáticas** unitarias e integrales en `tests/test_netflix_system.py`.
