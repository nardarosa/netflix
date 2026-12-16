# Evaluación Offline sobre USUARIOS HUMANOS REALES DE MOVIELENS (Zero-Leakage @ K=10)

* **Datos Humanos Independientes:** `250` usuarios reales del dataset público **MovieLens (GroupLens)** cruzados por `imdbId` (`tconst`) sobre `1,776` títulos candidatos.
* **Partición Temporal Estricta Sin Fuga:** Para cada usuario humano se ocultó cronológicamente su última película calificada con $\ge 4.0$ estrellas **antes** de entrenar la factorización matricial colaborativa (`SVD 64d`), garantizando **0% de circularidad**.

## Resultados Auditados sobre Logs Humanos Reales

| Arquitectura Evaluada | Recall@10 (Hit Rate) | NDCG@10 (Ranking) | Diversidad Intra-Lista | Cobertura de Catálogo |
| :--- | :---: | :---: | :---: | :---: |
| **1. Baseline: Popularidad Global Pura** | 0.8% | 0.0024 | 77.1% | 0.84% |
| **2. Baseline: Contenido Simple (Solo Géneros)** | 3.2% | 0.02 | 10.4% | 34.29% |
| **3. Intermedio: Dual TF-IDF + SVD Contenido + Grafo Actores** | 6.8% | 0.0366 | 35.8% | 39.7% |
| **4. Propuesto v9: Híbrido Colaborativo MovieLens + NLP + Grafo** | **12.8%** | **0.0782** | **54.3%** | **34.4%** |
