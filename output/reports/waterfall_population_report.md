# Reporte de Auditoría y Cascada de Población (Etapa 2 — Plataforma 100% Internacional `v14.1`)

- **1. Total Títulos Filtrados en Basics (Movies/Series no adultas):** 1,130,064
- **2. Total Títulos con Ratings Registrados en IMDb:** 1,727,016
- **3. Catálogo Maestro Global Integrado 1:1 (Join Canónico + Filtro Temporal y ≥100 Votos):** 132,887 (`11.76%` de retención)
- **4. Depuración a Catálogo 100% Internacional (Exclusión Estricta de EE. UU. / Hollywood):** **83,836** obras internacionales (`49,051` producciones de EE. UU. excluidas; origen verificado vía `production_countries` TMDB + API oficial)
- **5. Catálogo Internacional Activo en Interfaz Netflix y Recomendador Híbrido (≥500 votos, 0% EE. UU.):** **39,608** películas y series internacionales
- **6. Éxitos Internacionales Canónicos Verificados en Netflix Top 10 Oficial:** **2,113** títulos únicos

### Parámetros del Promedio Bayesiano:
- **Media Global ($C$):** 6.82
- **Umbral de Votos p75 ($m$):** 1002
- **Fórmula Aplicada:** $WR = \frac{v}{v + m} \cdot R + \frac{m}{v + m} \cdot C$

### Fuentes Integradas en Grano `tconst`:
1. `title.basics` (Atributos de título primario/original, metraje y año)
2. `title.ratings` (Popularidad y calificación bayesiana estabilizada)
3. `title.akas` + `verified_production_countries.parquet` (`99.425` orígenes oficiales TMDB/API, `0` obras de Hollywood camufladas)
4. `empirical_movie_budgets.parquet` (`27.899` presupuestos reales deflactados a USD constantes de 2024 vía `US BLS CPI-U`)
5. `Netflix Top 10` (Horas de consumo acumuladas y semanas de permanencia)
