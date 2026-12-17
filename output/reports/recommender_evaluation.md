# Evaluación offline del recomendador (MovieLens, usuarios reales)

* **Sesiones evaluadas:** 250 sesiones de **160 usuarios distintos** de MovieLens.
  El re-ranker LambdaMART se entrenó con 155 sesiones de 98 usuarios diferentes
  (usuarios compartidos: 0).
* **Sin fuga:** cada objetivo oculto se quitó de la matriz de ratings antes de entrenar el filtrado colaborativo.
* **Candidatos:** 1,776 títulos internacionales con señal MovieLens; 26 tienen
  >= 350k votos y 1,750 tienen menos.
* **Importante:** los objetivos ocultos se eligieron con < 350k votos (mediana 90,457).
  Por eso se reportan dos escenarios.

## Escenario A: catálogo completo (1,776 candidatos)

**Ojo: esta comparación favorece al híbrido.** Los objetivos ocultos siempre tienen menos de 350k votos
(máximo 322,388), así que nunca son de las películas más votadas, que son justo las que recomienda
la popularidad. Por eso la ventaja del híbrido acá no cuenta como victoria: la comparación válida es la del escenario B
(nicho), que da empate.

| Modelo | Recall@10 | NDCG@10 | Diversidad intra-lista | Cobertura |
| :--- | :---: | :---: | :---: | :---: |
| Popularidad MovieLens (más usuarios que la calificaron) | 5.2% (13/250) | 0.0192 | 79.0% | 0.84% |
| Popularidad IMDb (más votos y mejor puntuada; referencia anterior) | 0.8% (2/250) | 0.0024 | 77.1% | 0.84% |
| Solo géneros | 3.2% (8/250) | 0.02 | 10.4% | 34.29% |
| Contenido (TF-IDF + LSA) + grafo de actores | 6.8% (17/250) | 0.0366 | 35.9% | 39.75% |
| Híbrido: contenido + CF MovieLens + grafo + LambdaMART | 13.6% (34/250) | 0.0771 | 54.5% | 35.02% |

## Escenario B: pool de nicho, < 350k votos (1,750 candidatos) — comparación justa contra popularidad

| Modelo | Recall@10 | NDCG@10 | Diversidad intra-lista | Cobertura |
| :--- | :---: | :---: | :---: | :---: |
| Popularidad MovieLens (más usuarios que la calificaron) | 15.2% (38/250) | 0.0918 | 74.3% | 0.8% |
| Popularidad IMDb (más votos y mejor puntuada; referencia anterior) | 6.4% (16/250) | 0.0318 | 78.3% | 0.8% |
| Solo géneros | 3.2% (8/250) | 0.02 | 10.2% | 34.57% |
| Contenido (TF-IDF + LSA) + grafo de actores | 7.2% (18/250) | 0.0403 | 34.8% | 40.4% |
| Híbrido: contenido + CF MovieLens + grafo + LambdaMART | 14.4% (36/250) | 0.08 | 54.7% | 34.97% |

## ¿La diferencia es robusta? (bootstrap pareado, 5.000 remuestreos de sesiones)

* Híbrido vs. popularidad MovieLens (pool de nicho): -0.8 p.p.
  (IC 95%: -6.8 a 5.2 p.p.)
* Híbrido vs. popularidad MovieLens (catálogo completo): 8.4 p.p.
  (IC 95%: 3.2 a 13.6 p.p.).
  Comparación que favorece al híbrido (ver escenario A); no se usa como victoria.
* Híbrido vs. popularidad IMDb (pool de nicho, referencia anterior): 8.0 p.p.
  (IC 95%: 2.8 a 13.2 p.p.)
* Híbrido vs. contenido + grafo (pool de nicho): 7.2 p.p.
  (IC 95%: 3.6 a 11.2 p.p.)

**Definición de popularidad.** El baseline principal es el de la clase: cuántos usuarios distintos de MovieLens
calificaron cada película, contados con las calificaciones de entrenamiento (sin los pares objetivo ocultos).
La popularidad por votos de IMDb queda como referencia, porque recomienda blockbusters que por construcción
nunca son el objetivo en el escenario A.

**Ventaja a defender: la cobertura.** El híbrido llega a recomendar el 34.97% del catálogo
de nicho; la popularidad MovieLens, el 0.8%.
