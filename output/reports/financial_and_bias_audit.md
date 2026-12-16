# Auditoría Financiera en USD Constantes 2024 (CPI-U) y Sesgo Empírico IMDb (ITU)

* **Películas auditadas con presupuesto verificado (TMDB):** `5820` largometrajes internacionales (*proxy de paridad de costos locales de rodaje; las series de TV no reportan presupuesto público estandarizado en TMDB*).
* **Ajuste por Inflación:** Todos los presupuestos históricos fueron deflactados a **USD Constantes de 2024** mediante el índice oficial **US BLS CPI-U** (`data/macro_internet_population_reference.json`).
* **Benchmark Hollywood (`US`, USD 2024):** `USD 22.0M` por producción equivalente.
* **Penetración Empírica de Votantes IMDb:** Calculada dividiendo el volumen real de votos IMDb del país sobre su población conectada a internet (**ITU / Banco Mundial**), sin constantes arbitrarias en el código.

## Top 12 Mercados por Eficiencia de Capital Real (Horas Top 10 / USD 1M de 2024)

| País | Costo Mediano Real (USD 2024 M) | ROI Taquilla Mediano | Penetración Empírica IMDb | Factor Corrección Sesgo | Horas Top 10 por USD 1M |
| :--- | :---: | :---: | :---: | :---: | :---: |
| CO - Colombia | USD 2.62M | 4.15x | 0.36 | 1.24x | **51.88M h** |
| ES - España | USD 5.67M | 1.02x | 0.46 | 1.21x | **10.56M h** |
| BR - Brasil | USD 2.87M | 0.57x | 0.36 | 1.24x | **10.28M h** |
| MX - México | USD 3.38M | 1.59x | 0.36 | 1.24x | **7.46M h** |
| NO - Noruega | USD 4.46M | 1.01x | 0.62 | 1.14x | **6.0M h** |
| PL - Polonia | USD 2.79M | 1.81x | 0.36 | 1.24x | **5.95M h** |
| AU - Australia | USD 5.24M | 0.97x | 0.46 | 1.21x | **5.82M h** |
| KR - Corea del Sur | USD 9.29M | 3.37x | 0.51 | 1.19x | **4.86M h** |
| NG - Nigeria | USD 1.4M | 0.67x | 0.36 | 1.24x | **4.5M h** |
| TR - Turquía | USD 2.96M | 1.5x | 0.36 | 1.24x | **4.37M h** |
| SE - Suecia | USD 4.65M | 1.65x | 0.47 | 1.20x | **4.33M h** |
| DK - Dinamarca | USD 5.58M | 0.87x | 0.72 | 1.11x | **3.84M h** |
