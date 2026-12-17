# Auditoría de homónimos en el cruce Top 10 de Netflix ↔ catálogo

El Top 10 trae solo el nombre del título. Lo cruzamos por nombre con el catálogo (si hay varios con el mismo nombre
gana el de más votos), así que un nombre repetido puede asignar horas a la obra equivocada. Esta auditoría **mide**
el problema con señales verificables y **no modifica** el catálogo maestro (ver `src/top10_validation.py`).

Corte del Top 10 semanal: última semana **2023-10-22**.

## Cómo detectamos un cruce mal asignado
* **Seguro:** la categoría del Top 10 (Films / TV) no coincide con el tipo del título asignado, o el título se
  estrenó después de su última semana en el Top 10.
* **Sospechoso (no seguro):** además de los seguros, películas estrenadas más de 5 años antes de su primera semana en
  el Top 10 o series más de 15 años antes (puede ser un clásico con licencia nueva).

## Resultados

| Alcance | Títulos cruzados | Horas (M) | Mal asignado seguro (títulos / horas) | Sospechoso total (títulos / horas) |
| :--- | :---: | :---: | :---: | :---: |
| Todo el catálogo cruzado | 4,471 | 78,454.5 | 89 (1.99%) / 4,618.3 M (**5.89%**) | 1695 (37.91%) / 7,763.3 M (9.9%) |
| Sin EE. UU. | 2,113 | 33,682.7 | 40 (1.89%) / 892.7 M (**2.65%**) | 428 (20.26%) / 2,079.1 M (6.17%) |
| **Alcance de la matriz de hubs** (sin EE. UU., estreno desde 2015) | 1,763 | 31,306.6 | 27 (1.53%) / 245.9 M (**0.79%**) | 123 (6.98%) / 285.1 M (0.91%) |

El problema grande está en EE. UU. (títulos con nombres genéricos como "Dahmer", "The Watcher" o "The Lincoln Lawyer"),
que **no entra** en la decisión de inversión. En los países que sí analizamos, el error seguro es de
**0.79% de las horas** (27 títulos).

### Ranking de horas del Top 10 por país (alcance de hubs), antes y después de excluir los dudosos
| # | Con todo | Sin mal asignados seguros | Sin sospechosos |
| :---: | :--- | :--- | :--- |
| 1 | KR 9,662.3 | KR 9,652.4 | KR 9,652.4 |
| 2 | GB 3,969.7 | ES 3,961.9 | ES 3,961.9 |
| 3 | ES 3,961.9 | GB 3,877.9 | GB 3,877.9 |
| 4 | CO 1,545.0 | CO 1,545.0 | CO 1,545.0 |
| 5 | DE 1,430.1 | DE 1,430.1 | DE 1,428.2 |
| 6 | FR 1,191.6 | FR 1,183.6 | FR 1,172.3 |

**Corea del Sur sigue primera** en las tres versiones (9.662 M de horas, error seguro de
0.1% de sus horas).

### Error por país (alcance de hubs, principales por horas)
| País | Horas (M) | % de horas mal asignadas (seguro) | % sospechoso |
| :--- | :---: | :---: | :---: |
| KR | 9,662.3 | 0.1% | 0.1% |
| GB | 3,969.7 | 2.31% | 2.31% |
| ES | 3,961.9 | 0.0% | 0.0% |
| CO | 1,545.0 | 0.0% | 0.0% |
| DE | 1,430.1 | 0.0% | 0.13% |
| FR | 1,191.6 | 0.67% | 1.62% |
| BR | 1,059.0 | 0.0% | 0.0% |
| IN | 994.9 | 3.34% | 3.34% |
| MX | 952.4 | 0.0% | 0.63% |
| TR | 907.1 | 3.49% | 3.49% |
| PL | 853.8 | 0.0% | 0.0% |
| JP | 760.6 | 7.57% | 7.57% |

### Ejemplos mal asignados seguros (alcance de hubs)
| Título del Top 10 | Asignado a | Categoría Top 10 | Horas (M) |
| :--- | :--- | :--- | :---: |
| Barbarians | movie 2021 (GB) | TV (Non-English) | 65.6 |
| Blackout | movie 2024 (IN) | Films (English) | 33.2 |
| My Happy Marriage | movie 2023 (JP) | TV (Non-English) | 29.0 |
| First Love | movie 2019 (JP) | TV (Non-English) | 28.6 |
| Love Is in the Air | tvSeries 2020 (TR) | Films (English) | 28.0 |
| The Stranger | tvMiniSeries 2020 (GB) | Films (English) | 26.2 |
| War Sailor | movie 2022 (NO) | TV (Non-English) | 13.6 |
| Kingdom | tvSeries 2019 (KR) | Films (Non-English) | 9.9 |

### Ejemplos mal asignados seguros fuera del alcance (EE. UU.)
| Título del Top 10 | Asignado a | Categoría Top 10 | Horas (M) |
| :--- | :--- | :--- | :---: |
| Dahmer | movie 2002 | TV (English) | 962.5 |
| The Lincoln Lawyer | movie 2011 | TV (English) | 641.3 |
| The Watcher | movie 2000 | TV (English) | 395.0 |

### Caso *Café con aroma de mujer*
* Asignado a tvSeries 1993 (CO, 826 votos); primera semana en el Top 10: 2022-01-02; 813.5 M de horas; marcado sospechoso: sí; dentro del alcance de la matriz de hubs (estreno >= 2015): no.

## Por qué no corregimos el catálogo maestro
Corregirlo exigiría reconstruirlo desde `title.akas` y los `.tsv.gz` de IMDb (que no están), y las horas del maestro
alimentan la etiqueta de éxito del modelo ML, la matriz de hubs y el recomendador. Con el error acotado a
menos de 1 % de las horas en el alcance que usamos, y sin cambiar el orden de los países, medimos y dejamos las
banderas disponibles (`build_top10_match_audit`). La auditoría financiera por película **sí** las usa y excluye los
cruces mal asignados seguros.
