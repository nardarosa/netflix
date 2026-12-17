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

| Modelo | Recall@10 | NDCG@10 | Diversidad intra-lista | Cobertura |
| :--- | :---: | :---: | :---: | :---: |
| Popularidad (lo más votado y mejor puntuado) | 0.8% (2/250) | 0.0024 | 77.1% | 0.84% |
| Solo géneros | 3.2% (8/250) | 0.02 | 10.4% | 34.29% |
| Contenido (TF-IDF + LSA) + grafo de actores | 6.8% (17/250) | 0.0366 | 35.9% | 39.75% |
| Híbrido: contenido + CF MovieLens + grafo + LambdaMART | 13.6% (34/250) | 0.0771 | 54.5% | 35.02% |

## Escenario B: pool de nicho, < 350k votos (1,750 candidatos) — comparación justa contra popularidad

| Modelo | Recall@10 | NDCG@10 | Diversidad intra-lista | Cobertura |
| :--- | :---: | :---: | :---: | :---: |
| Popularidad (lo más votado y mejor puntuado) | 6.4% (16/250) | 0.0318 | 78.3% | 0.8% |
| Solo géneros | 3.2% (8/250) | 0.02 | 10.2% | 34.57% |
| Contenido (TF-IDF + LSA) + grafo de actores | 7.2% (18/250) | 0.0403 | 34.8% | 40.4% |
| Híbrido: contenido + CF MovieLens + grafo + LambdaMART | 14.4% (36/250) | 0.08 | 54.7% | 34.97% |

## ¿La diferencia es robusta? (bootstrap pareado, 5.000 remuestreos de sesiones)

* Híbrido vs. popularidad (pool de nicho): 8.0 p.p.
  (IC 95%: 2.8 a 13.2 p.p.)
* Híbrido vs. contenido + grafo (pool de nicho): 7.2 p.p.
  (IC 95%: 3.6 a 11.2 p.p.)

Lectura: en el escenario A la popularidad recomienda casi siempre títulos con más de 350k votos, que por
construcción nunca son el objetivo. En el escenario B todos compiten en el mismo segmento.
