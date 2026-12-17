# Análisis histórico de alcance regional por era tecnológica (Etapa 3)

Nota: "regiones" = cantidad de regiones con título registrado en `title.akas` de IMDb. Es un indicador de
distribución internacional, no de audiencia.

### Línea base del catálogo analizado
- **Rating bayesiano medio:** 6.53
- **Mediana de regiones por título:** 10.0
- **Títulos con >= 5 regiones:** 84.19%
- **Títulos que aparecen en el Top 10 de Netflix:** 4,471

### Evolución por era tecnológica y origen

| Era tecnológica | Segmento | Títulos | Rating bayesiano | Mediana regiones | >= 5 regiones | >= 10 regiones | Títulos en Top 10 Netflix | Horas vistas Netflix (M) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| VHS_Era (1980-1996) | Anglo (US/UK) | 7,770 | 6.38 | 19.0 | 97.94% | 85.96% | 146 | 348.1 M |
| VHS_Era (1980-1996) | Non-Anglo (Regional) | 11,164 | 6.71 | 8.0 | 72.87% | 42.31% | 23 | 935.3 M |
| DVD_Era (1997-2009) | Anglo (US/UK) | 12,780 | 6.42 | 12.0 | 95.27% | 65.34% | 592 | 2701.1 M |
| DVD_Era (1997-2009) | Non-Anglo (Regional) | 17,439 | 6.61 | 8.0 | 69.83% | 39.78% | 131 | 752.7 M |
| Early_Streaming (2010-2016) | Anglo (US/UK) | 12,832 | 6.41 | 10.0 | 94.25% | 55.42% | 613 | 7145.5 M |
| Early_Streaming (2010-2016) | Non-Anglo (Regional) | 17,122 | 6.58 | 9.0 | 74.77% | 44.45% | 270 | 470.8 M |
| Global_SVOD (2017-2024) | Anglo (US/UK) | 17,506 | 6.41 | 11.0 | 95.57% | 65.13% | 1,121 | 38982.8 M |
| Global_SVOD (2017-2024) | Non-Anglo (Regional) | 27,102 | 6.58 | 11.0 | 82.67% | 58.31% | 1,547 | 27016.6 M |

### Hallazgos (calculados desde la tabla)
1. **Global_SVOD (2017-2024):** el contenido no anglosajón llega a una mediana de **11 regiones**
   (vs. 9 en Early_Streaming (2010-2016)) y el **82.67%** de sus títulos supera las 5 regiones
   (vs. 74.77% en la era anterior). En el Top 10 de Netflix aporta 1,547 títulos y
   27,016.6 M de horas, contra 1,121 títulos y 38,982.8 M de horas del contenido anglo.
2. **La brecha con el contenido anglo se achica:** en VHS_Era (1980-1996) la diferencia en títulos con >= 5 regiones era de
   25.1 p.p. (97.94% vs. 72.87%); en Global_SVOD (2017-2024) es de 12.9 p.p.
   (95.57% vs. 82.67%). Con el umbral de >= 10 regiones: 58.31% no anglo vs. 65.13% anglo
   (el contenido anglo sigue adelante).
3. **Cautela:** es una asociación temporal, no un efecto causal. Parte del aumento puede deberse a que IMDb registra
   más títulos alternativos en obras recientes, y el Top 10 de Netflix solo existe desde 2021.

### Lugares semanales en los Top 10 por país (apariciones), no títulos distintos
Fuente: `data/netflix_top10_countries.tsv`, 225,760 lugares (un título en el ranking de un país en una
semana), de **2021-07-04** a **2023-10-22** (fecha de corte: último dato publicado del Top 10
semanal que usamos). 2021 cubre solo desde julio y 2023 solo hasta octubre, así que comparamos porcentajes, no totales.

| Año | Semanas | Lugares | No anglo | Anglo (US/GB) | Sin origen | % no anglo (sobre los que tienen origen) | % no anglo (sobre todos los lugares) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2021 | 26 | 48,880 | 12,311 | 28,712 | 7,857 | **30.0%** | 25.2% |
| 2022 | 52 | 96,900 | 28,364 | 53,092 | 15,444 | **34.8%** | 29.3% |
| 2023 | 43 | 79,980 | 24,495 | 40,953 | 14,532 | **37.4%** | 30.6% |

**Cómo leerlo:** esto mide cuánto del espacio de los rankings por país ocupa el contenido no anglo. Es otra cosa que
los 1.547 vs. 1.121 títulos distintos de la tabla de eras: allí cada título cuenta una vez; acá cuenta una vez por
país y por semana. "Sin origen" son lugares de títulos que no cruzan con el catálogo maestro (menos de 100 votos
en IMDb o nombres que no coinciden); no entran en la primera columna de porcentaje.
