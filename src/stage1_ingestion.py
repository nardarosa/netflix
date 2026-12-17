"""
ETAPA 1: Ingesta, perfilado y optimización de memoria.
Convierte los archivos de IMDb y Netflix Top 10 a Parquet columnar con DuckDB (tipos chicos, filtros tempranos)
y mide el pico de memoria de cada paso:
* `tracemalloc`: pico de memoria asignada por Python (pandas/numpy). No ve la memoria interna de DuckDB (C++).
* Pico de memoria del proceso (working set / max RSS), que sí incluye DuckDB.

Uso:
    python src/stage1_ingestion.py                 # convierte crudos -> parquet (si están los .tsv.gz) y mide memoria
    python src/stage1_ingestion.py --profile-only  # solo mide memoria leyendo los parquets existentes (no los pisa)
"""

import json
import os
import sys
import time
import tracemalloc
from pathlib import Path

import duckdb
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RAW_DATASETS, PARQUET_FILES, REPORTS_DIR, TARGET_TITLE_TYPES

MEM_REPORT_FILE = REPORTS_DIR / "mem_profile_report.json"


def process_peak_memory_mb() -> float | None:
    """Pico de memoria del proceso completo (incluye DuckDB). Windows: PeakWorkingSetSize; Unix: ru_maxrss."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes

            class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
                ]

            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
            get_proc = ctypes.windll.kernel32.GetCurrentProcess
            get_proc.restype = wintypes.HANDLE
            get_info = ctypes.windll.psapi.GetProcessMemoryInfo
            get_info.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESS_MEMORY_COUNTERS), wintypes.DWORD]
            get_info.restype = wintypes.BOOL
            if get_info(get_proc(), ctypes.byref(counters), counters.cb):
                return round(counters.PeakWorkingSetSize / (1024 ** 2), 1)
            return None
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(peak / 1024 / (1024 if sys.platform == "darwin" else 1), 1)
    except Exception:
        return None


def measure_memory(fn, *args, **kwargs) -> tuple[object, dict]:
    """Ejecuta `fn` midiendo con tracemalloc el pico de memoria Python y el tiempo transcurrido."""
    tracemalloc.start()
    t0 = time.time()
    result = fn(*args, **kwargs)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, {
        "python_heap_peak_mb": round(peak / (1024 ** 2), 2),
        "python_heap_after_mb": round(current / (1024 ** 2), 2),
        "elapsed_seconds": round(time.time() - t0, 2),
    }

def profile_and_convert_basics() -> dict:
    raw_path = RAW_DATASETS["basics"]
    out_path = PARQUET_FILES["basics"]
    
    print(f"\n[Etapa 1] Procesando {raw_path.name} desde data/ con DuckDB...")
    t0 = time.time()
    con = duckdb.connect()
    types_in = ", ".join(f"'{t}'" for t in TARGET_TITLE_TYPES)
    
    query = f"""
    COPY (
        SELECT 
            tconst::VARCHAR AS tconst,
            titleType::VARCHAR AS titleType,
            primaryTitle::VARCHAR AS primaryTitle,
            isAdult::INT8 AS isAdult,
            TRY_CAST(startYear AS INT16) AS startYear,
            TRY_CAST(runtimeMinutes AS INT32) AS runtimeMinutes,
            genres::VARCHAR AS genres
        FROM read_csv(
            '{raw_path.as_posix()}',
            header=true,
            delim='\\t',
            nullstr='\\N',
            compression='gzip'
        )
        WHERE isAdult = 0 
          AND titleType IN ({types_in})
    ) TO '{out_path.as_posix()}' (FORMAT 'PARQUET', COMPRESSION 'SNAPPY');
    """
    con.execute(query)
    elapsed = time.time() - t0
    total_processed = con.execute(f"SELECT COUNT(*) FROM '{out_path.as_posix()}'").fetchone()[0]
    
    metrics = {
        "dataset": "title.basics",
        "processed_rows": total_processed,
        "parquet_size_mb": round(out_path.stat().st_size / (1024**2), 2),
        "raw_size_mb": round(raw_path.stat().st_size / (1024**2), 2),
        "elapsed_seconds": round(elapsed, 2)
    }
    print(f"  -> Guardado: {out_path.name} ({metrics['processed_rows']:,} filas en {metrics['elapsed_seconds']}s)")
    return metrics

def profile_and_convert_ratings() -> dict:
    raw_path = RAW_DATASETS["ratings"]
    out_path = PARQUET_FILES["ratings"]
    
    print(f"\n[Etapa 1] Procesando {raw_path.name} desde data/ con DuckDB...")
    t0 = time.time()
    con = duckdb.connect()
    
    query = f"""
    COPY (
        SELECT 
            tconst::VARCHAR AS tconst,
            TRY_CAST(averageRating AS FLOAT) AS averageRating,
            TRY_CAST(numVotes AS INT32) AS numVotes
        FROM read_csv(
            '{raw_path.as_posix()}',
            header=true,
            delim='\\t',
            nullstr='\\N',
            compression='gzip'
        )
    ) TO '{out_path.as_posix()}' (FORMAT 'PARQUET', COMPRESSION 'SNAPPY');
    """
    con.execute(query)
    elapsed = time.time() - t0
    total_processed = con.execute(f"SELECT COUNT(*) FROM '{out_path.as_posix()}'").fetchone()[0]
    
    metrics = {
        "dataset": "title.ratings",
        "processed_rows": total_processed,
        "parquet_size_mb": round(out_path.stat().st_size / (1024**2), 2),
        "raw_size_mb": round(raw_path.stat().st_size / (1024**2), 2),
        "elapsed_seconds": round(elapsed, 2)
    }
    print(f"  -> Guardado: {out_path.name} ({metrics['processed_rows']:,} filas en {metrics['elapsed_seconds']}s)")
    return metrics

def profile_and_convert_netflix_top10() -> dict:
    raw_global = RAW_DATASETS["netflix_global"]
    raw_countries = RAW_DATASETS["netflix_countries"]
    out_agg = PARQUET_FILES["netflix_agg"]
    
    print(f"\n[Etapa 1] Procesando y agregando Netflix Top 10 Semanal...")
    t0 = time.time()
    con = duckdb.connect()
    
    query = f"""
    COPY (
        WITH countries_agg AS (
            SELECT 
                LOWER(TRIM(show_title)) AS clean_title,
                COUNT(DISTINCT country_iso2) AS netflix_num_paises,
                MAX(cumulative_weeks_in_top_10) AS netflix_max_semanas_pais,
                STRING_AGG(DISTINCT country_iso2, ',') AS netflix_paises_top10
            FROM read_csv_auto('{raw_countries.as_posix()}', delim='\\t')
            GROUP BY LOWER(TRIM(show_title))
        ),
        global_agg AS (
            SELECT 
                LOWER(TRIM(show_title)) AS clean_title,
                FIRST(category) AS netflix_categoria,
                MAX(cumulative_weeks_in_top_10) AS netflix_semanas_global,
                SUM(TRY_CAST(weekly_hours_viewed AS BIGINT)) AS netflix_total_horas_vistas
            FROM read_csv_auto('{raw_global.as_posix()}', delim='\\t')
            GROUP BY LOWER(TRIM(show_title))
        )
        SELECT 
            COALESCE(g.clean_title, c.clean_title) AS clean_title,
            g.netflix_categoria,
            COALESCE(g.netflix_semanas_global, c.netflix_max_semanas_pais, 1) AS netflix_semanas_top10,
            COALESCE(g.netflix_total_horas_vistas, 0) AS netflix_horas_vistas,
            COALESCE(c.netflix_num_paises, 1) AS netflix_paises_alcanzados,
            c.netflix_paises_top10,
            1 AS in_netflix_top10
        FROM global_agg g
        FULL OUTER JOIN countries_agg c ON g.clean_title = c.clean_title
    ) TO '{out_agg.as_posix()}' (FORMAT 'PARQUET', COMPRESSION 'SNAPPY');
    """
    con.execute(query)
    elapsed = time.time() - t0
    total_processed = con.execute(f"SELECT COUNT(*) FROM '{out_agg.as_posix()}'").fetchone()[0]
    
    metrics = {
        "dataset": "netflix_top10_aggregated",
        "processed_rows": total_processed,
        "parquet_size_mb": round(out_agg.stat().st_size / (1024**2), 2),
        "elapsed_seconds": round(elapsed, 2)
    }
    print(f"  -> Guardado: {out_agg.name} ({metrics['processed_rows']:,} títulos de Netflix Top 10 consolidados en {metrics['elapsed_seconds']}s)")
    return metrics

def profile_memory_on_existing_parquets() -> list[dict]:
    """
    Corrida de perfilado que NO escribe parquets: compara cargar un archivo "a lo bruto" (todas las columnas,
    tipos por defecto) contra cargar solo lo necesario, con tipos chicos y filtrando antes (pushdown en DuckDB).
    """
    basics_p, ratings_p = PARQUET_FILES["basics"], PARQUET_FILES["ratings"]
    results = []

    def _naive_basics():
        df = pd.read_parquet(basics_p)
        df = df.astype({c: "object" for c in df.columns if str(df[c].dtype) == "string"})
        return int(df.memory_usage(deep=True).sum()), len(df)

    def _optimized_basics():
        con = duckdb.connect()
        df = con.execute(f"""
            SELECT titleType, startYear, runtimeMinutes, genres
            FROM '{basics_p.as_posix()}'
            WHERE startYear BETWEEN 2015 AND 2023
        """).df()
        con.close()
        df["titleType"] = df["titleType"].astype("category")
        df["genres"] = df["genres"].astype("category")
        df["startYear"] = pd.to_numeric(df["startYear"], downcast="integer")
        df["runtimeMinutes"] = pd.to_numeric(df["runtimeMinutes"], downcast="float")
        return int(df.memory_usage(deep=True).sum()), len(df)

    def _naive_ratings():
        df = pd.read_parquet(ratings_p)
        df = df.astype({"averageRating": "float64", "numVotes": "int64"})
        return int(df.memory_usage(deep=True).sum()), len(df)

    def _optimized_ratings():
        df = pd.read_parquet(ratings_p, columns=["tconst", "averageRating", "numVotes"],
                             filters=[("numVotes", ">=", 100)])
        df["averageRating"] = df["averageRating"].astype("float32")
        df["numVotes"] = pd.to_numeric(df["numVotes"], downcast="unsigned")
        return int(df.memory_usage(deep=True).sum()), len(df)

    for dataset, path, variants in [
        ("title_basics.parquet", basics_p, [
            ("todas las columnas, tipos por defecto", _naive_basics),
            ("4 columnas, 2015-2023, category/int16 (filtro en DuckDB)", _optimized_basics),
        ]),
        ("title_ratings.parquet", ratings_p, [
            ("todas las filas, float64/int64", _naive_ratings),
            ("numVotes >= 100, float32/uint (filtro al leer)", _optimized_ratings),
        ]),
    ]:
        if not path.exists():
            continue
        for label, fn in variants:
            (df_bytes, n_rows), mem = measure_memory(fn)
            results.append({
                "dataset": dataset,
                "variant": label,
                "rows_loaded": n_rows,
                "dataframe_memory_mb": round(df_bytes / (1024 ** 2), 2),
                **mem,
            })
            print(f"  -> {dataset} | {label}: {n_rows:,} filas | DataFrame {results[-1]['dataframe_memory_mb']} MB "
                  f"| pico Python {mem['python_heap_peak_mb']} MB")
    return results


def _write_mem_report(updates: dict) -> dict:
    report = {}
    if MEM_REPORT_FILE.exists():
        try:
            report = json.loads(MEM_REPORT_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            report = {}
    report.update(updates)
    MEM_REPORT_FILE.write_text(json.dumps(report, indent=4, ensure_ascii=False), encoding="utf-8")
    return report


def run_memory_profile_only() -> dict:
    print("\n[Etapa 1] Perfilado de memoria sobre los parquets existentes (no se reescribe ningún archivo)...")
    profile = profile_memory_on_existing_parquets()
    return _write_mem_report({
        "memory_profile_existing_parquets": {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "note": ("tracemalloc mide la memoria asignada por Python; no ve buffers de Arrow ni de DuckDB (C++), por eso "
                     "dataframe_memory_mb puede superar al pico de tracemalloc. process_peak_mb es el pico del proceso completo."),
            "results": profile,
            "process_peak_mb": process_peak_memory_mb(),
        }
    })


def run_stage1() -> dict:
    raw_needed = [RAW_DATASETS["basics"], RAW_DATASETS["ratings"]]
    if not all(p.exists() for p in raw_needed):
        print("[Etapa 1] No están los .tsv.gz crudos de IMDb en data/: se conservan los parquets y solo se perfila memoria.")
        return run_memory_profile_only()

    stages = []
    for fn in (profile_and_convert_basics, profile_and_convert_ratings, profile_and_convert_netflix_top10):
        metrics, mem = measure_memory(fn)
        metrics["python_heap_peak_mb"] = mem["python_heap_peak_mb"]
        stages.append(metrics)

    report = _write_mem_report({
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "method": "DuckDB (lectura de .tsv.gz, tipos chicos, filtros tempranos) -> Parquet Snappy",
        "stages": stages,
        "process_peak_mb_after_ingestion": process_peak_memory_mb(),
    })
    run_memory_profile_only()
    print(f"\n[Etapa 1 Completada] Métricas guardadas en {MEM_REPORT_FILE}")
    return report


if __name__ == "__main__":
    if "--profile-only" in sys.argv:
        run_memory_profile_only()
    else:
        run_stage1()
