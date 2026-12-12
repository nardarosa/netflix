# Evaluación Offline sobre USUARIOS HUMANOS REALES DE MOVIELENS (Zero-Leakage @ K=10)

* **Datos Humanos Independientes:** `400` usuarios reales del dataset público **MovieLens (GroupLens)** cruzados por `imdbId` (`tconst`) sobre `4,272` títulos candidatos.
* **Partición Temporal Estricta Sin Fuga:** Para cada usuario humano se ocultó cronológicamente su última película calificada con $\ge 4.0$ estrellas **antes** de entrenar la factorización matricial colaborativa (`SVD 64d`), garantizando **0% de circularidad**.

## Resultados Auditados sobre Logs Humanos Reales

| Arquitectura Evaluada | Recall@10 (Hit Rate) | NDCG@10 (Ranking) | Diversidad Intra-Lista | Cobertura de Catálogo |
| :--- | :---: | :---: | :---: | :---: |
| **1. Baseline: Popularidad Global Pura** | 1.75% | 0.0061 | 74.8% | 0.28% |
| **2. Baseline: Contenido Simple (Solo Géneros)** | 2.0% | 0.0092 | 6.6% | 21.44% |
| **3. Intermedio: Dual TF-IDF + SVD Contenido + Grafo Actores** | 3.75% | 0.0197 | 24.2% | 27.32% |
| **4. Propuesto v9: Híbrido Colaborativo MovieLens + NLP + Grafo** | **6.25%** | **0.0366** | **50.3%** | **26.24%** |
