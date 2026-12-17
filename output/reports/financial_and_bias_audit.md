# Auditoría Financiera en USD Constantes 2024 (CPI-U) y Sesgo Empírico IMDb (ITU)

* **Películas auditadas con presupuesto verificado (TMDB):** `5820` largometrajes internacionales (*proxy de paridad de costos locales de rodaje; las series de TV no reportan presupuesto público estandarizado en TMDB*).
* **Ajuste por Inflación:** Todos los presupuestos históricos fueron deflactados a **USD Constantes de 2024** mediante el índice oficial **US BLS CPI-U** (`data/macro_internet_population_reference.json`).
* **Benchmark Hollywood (`US`, USD 2024):** `USD 22.0M` por producción equivalente.
* **Penetración Empírica de Votantes IMDb:** Calculada dividiendo el volumen real de votos IMDb del país sobre su población conectada a internet (**ITU / Banco Mundial**), sin constantes arbitrarias en el código.

## Qué se corrigió: la eficiencia "horas por USD 1 M" mezclaba series con películas

La versión anterior dividía **todas** las horas del Top 10 del país (en su mayoría series) por el **costo mediano de
películas**. Eso no es comparable: las series no tienen presupuesto público y concentran la mayoría de las horas.
Ejemplo, Colombia: 2 películas y 6 series en el Top 10; 99.2% de sus horas son de series; el costo mediano sale de 12 películas con presupuesto. La métrica anterior daba 51.88 M h por USD 1 M mezclando esas horas con ese costo.

**Ahora la métrica es película contra película:** (horas promedio por película del país en el Top 10) / (costo mediano de
las películas auditadas). Los cruces por nombre mal asignados con seguridad se excluyen (`top10_homonyms_audit.md`) y solo cuentan títulos con horas publicadas (los que figuran únicamente en rankings por país no traen horas).
Solo se calcula si el país tiene **al menos 10 películas en el Top 10 (con horas) y 10 presupuestos auditados**;
si no, queda como "no calculable" (en la app se muestra "n/d"). Las series quedan sin métrica de eficiencia por falta de presupuesto.

## Eficiencia película vs. película (solo países con muestra suficiente)

| País | Costo mediano (USD 2024 M) | Películas auditadas (n) | Películas en Top 10 (n) | Horas por película en Top 10 (M) | Horas por USD 1 M (solo películas) | ROI taquilla mediano | Factor corrección sesgo IMDb |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| PL - Polonia | USD 2.79M | 59 | 33 | 22.38 | **8.02M h** | 1.81x | 1.24x |
| BR - Brasil | USD 2.87M | 99 | 18 | 20.3 | **7.07M h** | 0.57x | 1.24x |
| TR - Turquía | USD 2.96M | 60 | 21 | 17.78 | **6.01M h** | 1.5x | 1.24x |
| ES - España | USD 5.67M | 288 | 26 | 29.29 | **5.17M h** | 1.02x | 1.21x |
| DE - Alemania | USD 7.29M | 198 | 17 | 35.44 | **4.86M h** | 1.12x | 1.24x |
| AR - Argentina | USD 3.17M | 70 | 10 | 12.9 | **4.07M h** | 1.62x | 1.24x |
| MX - México | USD 3.38M | 85 | 19 | 13.34 | **3.95M h** | 1.59x | 1.24x |
| CA - Canadá | USD 6.96M | 295 | 12 | 22.25 | **3.2M h** | 0.28x | 1.19x |
| IN - India | USD 4.21M | 822 | 74 | 11.41 | **2.71M h** | 2.35x | 1.24x |
| FR - Francia | USD 10.49M | 700 | 23 | 27.12 | **2.59M h** | 0.91x | 1.19x |
| KR - Corea del Sur | USD 9.29M | 164 | 19 | 20.54 | **2.21M h** | 3.37x | 1.19x |
| IT - Italia | USD 8.62M | 200 | 19 | 17.53 | **2.03M h** | 0.71x | 1.24x |
| JP - Japón | USD 6.51M | 185 | 17 | 11.32 | **1.74M h** | 2.04x | 1.22x |

## Países donde la métrica NO es válida (muestra insuficiente o sin películas en el Top 10)

| País | Películas auditadas (n) | Películas en Top 10 (n) | Series en Top 10 (n) | % de horas Top 10 que son series | Motivo |
| :--- | :---: | :---: | :---: | :---: | :--- |
| CO - Colombia | 12 | 2 | 6 | 99.2% | menos de 10 películas en el Top 10 |
| AU - Australia | 115 | 5 | 4 | 70.2% | menos de 10 películas en el Top 10 |
| DK - Dinamarca | 90 | 6 | 2 | 51.3% | menos de 10 películas en el Top 10 |
| NO - Noruega | 113 | 8 | 2 | 33.8% | menos de 10 películas en el Top 10 |
| AT - Austria | 21 | 0 | 2 | 100.0% | menos de 10 películas en el Top 10 |
| BE - Bélgica | 149 | 4 | 2 | 42.7% | menos de 10 películas en el Top 10 |
| ZA - Sudáfrica | 25 | 4 | 3 | 45.0% | menos de 10 películas en el Top 10 |
| SE - Suecia | 68 | 7 | 2 | 15.5% | menos de 10 películas en el Top 10 |
| IL - Israel | 22 | 0 | 1 | 100.0% | menos de 10 películas en el Top 10 |
| TW - Taiwán | 14 | 3 | 1 | 41.9% | menos de 10 películas en el Top 10 |
| PT - Portugal | 13 | 0 | 1 | 100.0% | menos de 10 películas en el Top 10 |
| CL - Chile | 17 | 2 | 1 | 47.8% | menos de 10 películas en el Top 10 |
