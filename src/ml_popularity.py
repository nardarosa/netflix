"""
Baseline de popularidad según MovieLens (definición de la clase): una película es más popular cuanto más
usuarios distintos de MovieLens la calificaron.

La tabla `movielens_item_popularity.parquet` la genera `src/rebuild_directors_countries_and_cf.py` con las mismas
calificaciones que usa el filtrado colaborativo (sin los pares objetivo ocultos de cada sesión).
"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import PARQUET_DIR

POPULARITY_PARQUET = PARQUET_DIR / "movielens_item_popularity.parquet"


def movielens_popularity_scores(tconsts, tie_break_log_votes=None) -> np.ndarray:
    """
    Devuelve un puntaje por título = cantidad de usuarios de MovieLens que lo calificaron (0 si no tiene).
    El desempate entre títulos con igual cantidad usa los votos de IMDb en una escala diminuta (1e-6),
    solo para que el orden sea estable; no cambia el criterio principal.
    """
    if not POPULARITY_PARQUET.exists():
        raise FileNotFoundError(
            "Falta movielens_item_popularity.parquet: ejecutá `python src/rebuild_directors_countries_and_cf.py --cf-only`."
        )
    pop = pd.read_parquet(POPULARITY_PARQUET).set_index("tconst")["n_raters"]
    counts = pd.Series(list(tconsts)).map(pop).fillna(0).to_numpy(dtype=np.float64)
    if tie_break_log_votes is not None:
        counts = counts + 1e-6 * np.asarray(tie_break_log_votes, dtype=np.float64)
    return counts
