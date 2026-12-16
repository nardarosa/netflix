"""
Ingesta y Consolidación de Presupuestos Reales de Producción Audiovisual (v14.0)
================================================================================
Construye un dataset empírico verificable (`output/parquet/empirical_movie_budgets.parquet`)
cruzado por identificador canónico IMDb (`tconst`), combinando 3 fuentes públicas reales
y deflactando cada monto a **USD Constantes de 2024** mediante el índice oficial **US BLS CPI-U**:

1. **Datasets Abiertos TMDB-IMDb (HuggingFace Parquet Dumps):**
   - `HenryWaltson/TMDB-IMDB-Movies-Dataset` (~435k películas con `tconst` y `budget`).
   - `ada-datadruids/full_tmdb_movies_dataset` (~1M+ películas con `imdb_id` y `budget`).
2. **Wikidata Official SPARQL Endpoint (`https://query.wikidata.org/sparql`):**
   - Propiedades `wdt:P345` (IMDb ID) + `p:P2130` (Capital Cost / Presupuesto de producción)
     con unidad monetaria explícita (`USD`, `EUR`, `GBP`, `INR`, `JPY`, `KRW`, `CAD`, `AUD`, etc.),
     aportando presupuestos reales tanto de películas como de series internacionales.
3. **TMDB Official REST API (`TMDBClient` con credenciales `.env` + caché local verificada):**
   - Consulta directa a `/movie/{tmdb_id}` para obras internacionales prioritarias del catálogo.

Filtra errores conocidos de carga amateur en bases públicas (ej. placeholders `$1`, `$10`, `$100`
exigiendo `>= USD 10.000` y `<= USD 500.000.000`).
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import sys
import tempfile

import duckdb
import numpy as np
import pandas as pd
import requests

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import DATA_DIR, PARQUET_DIR, PARQUET_FILES
from src.tmdb_client import TMDBClient

OUT_BUDGETS_PARQUET = PARQUET_DIR / "empirical_movie_budgets.parquet"
OUT_VERIFIED_COUNTRIES_PARQUET = PARQUET_DIR / "verified_production_countries.parquet"
MACRO_REF_FILE = DATA_DIR / "macro_internet_population_reference.json"
CACHE_FILE = DATA_DIR / "tmdb_titles_cache.json"

TMDB_COUNTRY_NAME_TO_ISO2: dict[str, str] = {
    "United States of America": "US", "United Kingdom": "GB", "India": "IN", "Japan": "JP",
    "France": "FR", "Germany": "DE", "Italy": "IT", "Spain": "ES", "Canada": "CA",
    "South Korea": "KR", "Brazil": "BR", "Mexico": "MX", "Argentina": "AR", "Australia": "AU",
    "China": "CN", "Hong Kong": "HK", "Russia": "RU", "Soviet Union": "RU", "Turkey": "TR",
    "Sweden": "SE", "Denmark": "DK", "Norway": "NO", "Finland": "FI", "Iceland": "IS",
    "Poland": "PL", "Netherlands": "NL", "Belgium": "BE", "Switzerland": "CH", "Austria": "AT",
    "Ireland": "IE", "New Zealand": "NZ", "Taiwan": "TW", "Thailand": "TH", "Indonesia": "ID",
    "Philippines": "PH", "Czech Republic": "CZ", "Czechoslovakia": "CZ", "Hungary": "HU",
    "Romania": "RO", "Serbia": "RS", "Yugoslavia": "RS", "Greece": "GR", "Portugal": "PT",
    "Colombia": "CO", "Chile": "CL", "Peru": "PE", "Uruguay": "UY", "Venezuela": "VE",
    "Iran": "IR", "Israel": "IL", "Egypt": "EG", "South Africa": "ZA", "Nigeria": "NG",
    "Pakistan": "PK", "Bangladesh": "BD", "Vietnam": "VN", "Malaysia": "MY", "Singapore": "SG",
    "Ukraine": "UA", "Croatia": "HR", "Bulgaria": "BG", "Morocco": "MA", "Lebanon": "LB",
}

LANG_PRIMARY_ISO2: dict[str, str] = {
    "hi": "IN", "ta": "IN", "te": "IN", "ml": "IN", "kn": "IN", "bn": "IN", "mr": "IN", "pa": "IN",
    "ja": "JP", "ko": "KR", "tr": "TR", "th": "TH", "id": "ID", "tl": "PH", "vi": "VN",
    "pl": "PL", "ro": "RO", "hu": "HU", "cs": "CZ", "da": "DK", "sv": "SE", "no": "NO", "nb": "NO",
    "fi": "FI", "is": "IS", "nl": "NL", "it": "IT", "el": "GR", "ru": "RU", "uk": "UA", "fa": "IR", "he": "IL",
}

PLURICENTRIC_LANG_ISOS: dict[str, set[str]] = {
    "es": {"AR", "ES", "MX", "CO", "CL", "UY", "PE", "VE"},
    "pt": {"BR", "PT"},
    "fr": {"FR", "BE", "CA", "CH", "MA", "LB"},
    "de": {"DE", "AT", "CH"},
    "zh": {"HK", "TW", "CN", "SG"},
    "cn": {"HK", "TW", "CN", "SG"},
}

# Tasas de conversión históricas representativas hacia USD nominal para unidades monetarias de Wikidata (P2130)
WIKIDATA_CURRENCY_TO_USD: dict[str, float] = {
    "united states dollar": 1.0,
    "us dollar": 1.0,
    "euro": 1.10,
    "pound sterling": 1.28,
    "canadian dollar": 0.76,
    "australian dollar": 0.70,
    "new zealand dollar": 0.63,
    "swiss franc": 1.08,
    "indian rupee": 0.0135,
    "japanese yen": 0.0078,
    "south korean won": 0.00080,
    "chinese yuan": 0.143,
    "renminbi": 0.143,
    "hong kong dollar": 0.128,
    "new taiwan dollar": 0.032,
    "russian ruble": 0.014,
    "soviet ruble": 0.90,
    "brazilian real": 0.21,
    "mexican peso": 0.054,
    "argentine peso": 0.012,
    "swedish krona": 0.102,
    "danish krone": 0.148,
    "norwegian krone": 0.100,
    "polish złoty": 0.25,
    "polish zloty": 0.25,
    "czech koruna": 0.044,
    "hungarian forint": 0.0030,
    "turkish lira": 0.08,
    "thai baht": 0.029,
    "indonesian rupiah": 0.000066,
    "philippine peso": 0.018,
    "south african rand": 0.058,
    "israeli new shekel": 0.28,
    "french franc": 0.17,
    "deutsche mark": 0.56,
    "italian lira": 0.00057,
    "spanish peseta": 0.0066,
}

HF_PARQUET_SOURCES = [
    (
        "HF_HenryWaltson_TMDB_IMDb",
        "https://huggingface.co/api/datasets/HenryWaltson/TMDB-IMDB-Movies-Dataset/parquet/default/train/0.parquet",
        "tconst",
    ),
    (
        "HF_AdaDatadruids_TMDB_1M_0",
        "https://huggingface.co/api/datasets/ada-datadruids/full_tmdb_movies_dataset/parquet/default/train/0.parquet",
        "imdb_id",
    ),
    (
        "HF_AdaDatadruids_TMDB_1M_1",
        "https://huggingface.co/api/datasets/ada-datadruids/full_tmdb_movies_dataset/parquet/default/train/1.parquet",
        "imdb_id",
    ),
]


def get_cpi_deflator_to_2024(year: int | float | None, cpi_table: dict[str, float]) -> float:
    if year is None or pd.isna(year):
        return 1.15
    y = int(max(1970, min(2024, int(year))))
    if str(y) in cpi_table:
        return float(cpi_table[str(y)])
    keys = sorted(int(k) for k in cpi_table.keys())
    for i in range(len(keys) - 1):
        y0, y1 = keys[i], keys[i + 1]
        if y0 <= y <= y1:
            w = (y - y0) / max(1, y1 - y0)
            return float(cpi_table[str(y0)] * (1.0 - w) + cpi_table[str(y1)] * w)
    return 1.0


def _extract_hf_parquet_budgets(local_seed_dir: Path | None = None) -> pd.DataFrame:
    rows_frames: list[pd.DataFrame] = []
    con = duckdb.connect()

    with tempfile.TemporaryDirectory() as tmpd:
        tmp_dir = Path(tmpd)
        seed_candidates = {
            "HF_HenryWaltson_TMDB_IMDb": "hf_tmdb_imdb.parquet",
            "HF_AdaDatadruids_TMDB_1M_0": "ada_tmdb_0.parquet",
            "HF_AdaDatadruids_TMDB_1M_1": "ada_tmdb_1.parquet",
        }
        for src_label, url, id_col in HF_PARQUET_SOURCES:
            pq_path = None
            if local_seed_dir is not None:
                cand = local_seed_dir / seed_candidates.get(src_label, "__none__")
                if cand.exists() and cand.stat().st_size > 1_000_000:
                    pq_path = cand

            if pq_path is None:
                dl_target = tmp_dir / f"{src_label}.parquet"
                print(f"  -> Descargando dump público {src_label}...")
                try:
                    with requests.get(url, stream=True, timeout=90) as resp:
                        resp.raise_for_status()
                        with open(dl_target, "wb") as f_out:
                            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                                if chunk:
                                    f_out.write(chunk)
                    pq_path = dl_target
                except Exception as e:
                    print(f"  [Aviso] No se pudo descargar {src_label}: {e}")
                    continue

            df_sub = con.execute(f"""
                SELECT
                    TRIM(CAST({id_col} AS VARCHAR)) AS tconst,
                    TRY_CAST(budget AS DOUBLE) AS budget_nominal_usd,
                    COALESCE(TRY_CAST(revenue AS DOUBLE), 0.0) AS revenue_nominal_usd,
                    '{src_label}' AS source
                FROM '{pq_path.as_posix()}'
                WHERE {id_col} IS NOT NULL
                  AND STARTS_WITH(TRIM(CAST({id_col} AS VARCHAR)), 'tt')
                  AND TRY_CAST(budget AS DOUBLE) BETWEEN 10000.0 AND 500000000.0
            """).df()
            print(f"  -> {src_label}: {len(df_sub):,} presupuestos válidos extraídos.")
            rows_frames.append(df_sub)

    con.close()
    return pd.concat(rows_frames, ignore_index=True) if rows_frames else pd.DataFrame()


def _fetch_wikidata_sparql_budgets() -> pd.DataFrame:
    print("  -> Consultando API oficial Wikidata SPARQL (P345 IMDb ID + P2130 Capital Cost)...")
    sparql = """
    SELECT ?imdb ?cost ?unitLabel WHERE {
      ?item wdt:P345 ?imdb ;
            p:P2130 ?stmt .
      ?stmt psv:P2130 ?valNode .
      ?valNode wikibase:quantityAmount ?cost ;
               wikibase:quantityUnit ?unit .
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
    }
    """
    try:
        resp = requests.get(
            "https://query.wikidata.org/sparql",
            params={"query": sparql, "format": "json"},
            headers={"User-Agent": "NetflixAustralAnalytics/1.4 (Academic Data Science Pipeline)"},
            timeout=45,
        )
        resp.raise_for_status()
        bindings = resp.json().get("results", {}).get("bindings", [])
    except Exception as e:
        print(f"  [Aviso] Error consultando Wikidata SPARQL: {e}")
        return pd.DataFrame()

    records = []
    for b in bindings:
        tc = str(b.get("imdb", {}).get("value", "")).strip()
        if not tc.startswith("tt"):
            continue
        try:
            amt = float(b.get("cost", {}).get("value", 0.0))
        except (TypeError, ValueError):
            continue
        unit = str(b.get("unitLabel", {}).get("value", "")).strip().lower()
        fx = WIKIDATA_CURRENCY_TO_USD.get(unit)
        if fx is None:
            continue
        usd_val = amt * fx
        if 10_000.0 <= usd_val <= 500_000_000.0:
            records.append({
                "tconst": tc,
                "budget_nominal_usd": round(usd_val, 2),
                "revenue_nominal_usd": 0.0,
                "source": "Wikidata_SPARQL_P2130",
            })

    df_wd = pd.DataFrame(records)
    print(f"  -> Wikidata SPARQL: {len(df_wd):,} presupuestos multimoneda normalizados a USD.")
    return df_wd


def _fetch_tmdb_api_and_local_cache(existing_tconsts: set[str], max_extra_api_calls: int = 180) -> pd.DataFrame:
    cache = json.loads(CACHE_FILE.read_text(encoding="utf-8")) if CACHE_FILE.exists() else {}
    client = TMDBClient()

    # Consultar vía TMDB API películas internacionales relevantes en caché o en master que aún no tengan presupuesto
    if max_extra_api_calls > 0 and client.is_configured:
        con = duckdb.connect()
        master_p = PARQUET_FILES["master"]
        top_intl_movies = con.execute(f"""
            SELECT tconst
            FROM '{master_p.as_posix()}'
            WHERE domestic_region NOT IN ('US', 'UNKNOWN', 'XWW', 'XWG')
              AND titleType = 'movie'
              AND startYear BETWEEN 2015 AND 2024
            ORDER BY netflix_horas_vistas DESC, numVotes DESC
            LIMIT 800
        """).df()["tconst"].tolist()
        con.close()

        to_query = [tc for tc in top_intl_movies if tc not in existing_tconsts][:max_extra_api_calls]
        if to_query:
            print(f"  -> Consultando API REST oficial de TMDB para {len(to_query)} películas internacionales prioritarias...")

            def _fetch_one(tc: str):
                try:
                    info = cache.get(tc, {})
                    tmdb_id = info.get("tmdb_id")
                    if not tmdb_id:
                        found = client.find_by_imdb_id(tc, language="en-US")
                        if found and found.get("media_type") == "movie":
                            tmdb_id = found.get("id")
                    if tmdb_id:
                        url = f"{client.base_url}/movie/{tmdb_id}"
                        r = requests.get(url, params=client._get_params(language="en-US"), headers=client._get_headers(), timeout=6)
                        if r.status_code == 200:
                            d = r.json()
                            return tc, tmdb_id, float(d.get("budget") or 0.0), float(d.get("revenue") or 0.0)
                except Exception:
                    pass
                return tc, None, 0.0, 0.0

            updated_cache = False
            with ThreadPoolExecutor(max_workers=12) as ex:
                for fut in as_completed([ex.submit(_fetch_one, tc) for tc in to_query]):
                    tc, tid, bud, rev = fut.result()
                    if tid:
                        cache.setdefault(tc, {})
                        cache[tc]["tconst"] = tc
                        cache[tc]["tmdb_id"] = tid
                        cache[tc]["media_type"] = "movie"
                        if bud > 0:
                            cache[tc]["budget"] = int(bud)
                        if rev > 0:
                            cache[tc]["revenue"] = int(rev)
                        updated_cache = True
            if updated_cache:
                CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    records = []
    for tc, info in cache.items():
        if not isinstance(info, dict):
            continue
        bud = float(info.get("budget") or 0.0)
        rev = float(info.get("revenue") or 0.0)
        if 10_000.0 <= bud <= 500_000_000.0:
            records.append({
                "tconst": str(tc).strip(),
                "budget_nominal_usd": bud,
                "revenue_nominal_usd": max(0.0, rev),
                "source": "TMDB_Official_API",
            })
    print(f"  -> TMDB Official API + Cache: {len(records):,} presupuestos verificados.")
    return pd.DataFrame(records)


def build_empirical_budgets_dataset(local_seed_dir: Path | None = None, max_extra_api_calls: int = 180) -> pd.DataFrame:
    print("=" * 84)
    print("CONSTRUYENDO DATASET EMPÍRICO DE PRESUPUESTOS REALES (TMDB-IMDb + WIKIDATA + API)")
    print("=" * 84)

    df_hf = _extract_hf_parquet_budgets(local_seed_dir=local_seed_dir)
    df_wd = _fetch_wikidata_sparql_budgets()

    known_tcs = set()
    if not df_hf.empty:
        known_tcs.update(df_hf["tconst"].tolist())
    if not df_wd.empty:
        known_tcs.update(df_wd["tconst"].tolist())

    df_api = _fetch_tmdb_api_and_local_cache(existing_tconsts=known_tcs, max_extra_api_calls=max_extra_api_calls)

    frames = [f for f in (df_api, df_hf, df_wd) if not f.empty]
    if not frames:
        raise RuntimeError("No se pudieron obtener presupuestos reales de ninguna fuente.")

    df_all = pd.concat(frames, ignore_index=True)
    #Prioridad de consolidación por tconst: Wikidata_SPARQL_P2130 (trae divisa explícita real!) > TMDB_Official_API > HF_TMDB_IMDb
    priority_map = {
        "Wikidata_SPARQL_P2130": 1,
        "TMDB_Official_API": 2,
        "HF_HenryWaltson_TMDB_IMDb": 3,
        "HF_AdaDatadruids_TMDB_1M_0": 4,
        "HF_AdaDatadruids_TMDB_1M_1": 4,
    }
    df_all["src_prio"] = df_all["source"].map(priority_map).fillna(5)
    df_all = df_all.sort_values(by=["tconst", "src_prio", "revenue_nominal_usd"], ascending=[True, True, False])

    df_dedup = df_all.groupby("tconst", as_index=False).agg(
        budget_nominal_usd=("budget_nominal_usd", "first"),
        revenue_nominal_usd=("revenue_nominal_usd", "max"),
        budget_source=("source", "first"),
    )

    # Cruzar con año y país en master/basics para deflactar a USD 2024 y corregir cargas en moneda local (INR/JPY/KRW/RUB) en dumps TMDB
    macro_ref = json.loads(MACRO_REF_FILE.read_text(encoding="utf-8"))
    cpi_table = macro_ref["cpi_to_2024_usd"]
    eao_bench = macro_ref.get("eao_mpa_feature_film_cost_benchmark_usd2024_m", {})

    # Tasas de moneda local por 1 USD para países donde editores comunitarios de TMDB suelen cargar montos sin convertir a USD
    LOCAL_FX_PER_USD = {
        "IN": 72.0, "JP": 115.0, "KR": 1180.0, "ID": 14200.0, "HU": 310.0,
        "RU": 68.0, "CL": 820.0, "CO": 3600.0, "PK": 180.0, "BD": 95.0,
        "NG": 420.0, "TH": 33.0, "PH": 52.0, "TW": 30.5, "MX": 19.5,
        "AR": 120.0, "TR": 14.0, "IR": 42000.0, "VN": 23000.0,
    }

    con = duckdb.connect()
    basics_p = PARQUET_FILES["basics"]
    master_p = PARQUET_FILES["master"]
    yr_df = con.execute(f"SELECT tconst, startYear FROM '{basics_p.as_posix()}' WHERE startYear IS NOT NULL").df()
    cnt_df = con.execute(f"SELECT tconst, domestic_region FROM '{master_p.as_posix()}'").df()
    con.close()
    yr_map = dict(zip(yr_df["tconst"].tolist(), yr_df["startYear"].tolist()))
    cnt_map = dict(zip(cnt_df["tconst"].tolist(), cnt_df["domestic_region"].tolist()))

    df_dedup["startYear"] = df_dedup["tconst"].map(yr_map)
    df_dedup["country_code"] = df_dedup["tconst"].map(cnt_map).fillna("")

    cpi_mults = np.array([get_cpi_deflator_to_2024(y, cpi_table) for y in df_dedup["startYear"]], dtype=np.float64)
    raw_usd2024_m = (df_dedup["budget_nominal_usd"].values * cpi_mults) / 1_000_000.0

    cleaned_b_m = np.empty(len(df_dedup), dtype=np.float64)
    keep_mask = np.ones(len(df_dedup), dtype=bool)
    for idx_r, (b_m, src_s, cc_s) in enumerate(zip(raw_usd2024_m, df_dedup["budget_source"].tolist(), df_dedup["country_code"].tolist())):
        if src_s != "Wikidata_SPARQL_P2130" and cc_s and cc_s not in ("US", "GB", "CA", "AU", "NZ", "DE", "FR", "ES", "IT", "NL", "BE", "IE"):
            bench_c = float(eao_bench.get(cc_s, 4.0))
            max_plausible_c = max(38.0, bench_c * 6.5)
            if b_m > max_plausible_c:
                fx_div = LOCAL_FX_PER_USD.get(cc_s)
                if fx_div and (0.15 <= (b_m / fx_div) <= max_plausible_c):
                    b_m = b_m / fx_div
                else:
                    keep_mask[idx_r] = False
        cleaned_b_m[idx_r] = round(float(b_m), 4)

    df_dedup["budget_usd2024_m"] = cleaned_b_m
    df_dedup["revenue_usd2024_m"] = np.round((df_dedup["revenue_nominal_usd"].values * cpi_mults) / 1_000_000.0, 4)
    df_dedup = df_dedup[keep_mask].drop(columns=["country_code"]).reset_index(drop=True)

    # Acotar a rango físico razonable en USD constantes 2024 (0.015M = USD 15k hasta 480M)
    df_dedup = df_dedup[df_dedup["budget_usd2024_m"].between(0.015, 480.0)].reset_index(drop=True)
    df_dedup.to_parquet(OUT_BUDGETS_PARQUET, engine="pyarrow", compression="snappy", index=False)

    con = duckdb.connect()
    cov = con.execute(f"""
        SELECT
            (SELECT COUNT(*) FROM '{OUT_BUDGETS_PARQUET.as_posix()}') AS total_empirical_budgets,
            COUNT(*) AS matched_in_master_intl,
            COUNT(DISTINCT m.domestic_region) AS intl_countries_covered,
            SUM(CASE WHEN m.startYear BETWEEN 2015 AND 2023 THEN 1 ELSE 0 END) AS matched_ml_2015_2023_intl
        FROM '{master_p.as_posix()}' m
        INNER JOIN '{OUT_BUDGETS_PARQUET.as_posix()}' b ON m.tconst = b.tconst
        WHERE m.domestic_region NOT IN ('US', 'UNKNOWN', 'XWW', 'XWG')
    """).df().to_dict(orient="records")[0]
    con.close()

    print(f"[✓] Guardado en {OUT_BUDGETS_PARQUET.name} ({round(OUT_BUDGETS_PARQUET.stat().st_size / 1024, 1)} KB):")
    print(f"    • Total obras únicas con presupuesto real verificado: {cov['total_empirical_budgets']:,}")
    print(f"    • Obras INTERNACIONALES (no-US) cruzadas en Catálogo Maestro: {cov['matched_in_master_intl']:,} ({cov['intl_countries_covered']} países)")
    print(f"    • Obras INTERNACIONALES (no-US) cruzadas en Ventana ML 2015–2023: {cov['matched_ml_2015_2023_intl']:,}")

    export_verified_production_countries(local_seed_dir=local_seed_dir)
    return df_dedup


def export_verified_production_countries(local_seed_dir: Path | None = None) -> pd.DataFrame:
    """
    Extrae los países productores verificados (`production_countries` + `original_language`) de los
    dumps públicos TMDB-IMDb y de la caché oficial TMDB API (`4.500+` películas y series) para erradicar
    obras de Hollywood camufladas en `title.akas` por pistas de doblaje regional (ej. Hindi/Japonés).
    """
    master_p = PARQUET_FILES["master"]
    anom_p = PARQUET_DIR / "ml_raw_anomalies_2015_2023.parquet"
    con = duckdb.connect()
    union_anom = f"UNION SELECT tconst, domestic_region FROM '{anom_p.as_posix()}'" if anom_p.exists() else ""
    target_df = con.execute(f"SELECT tconst, domestic_region FROM '{master_p.as_posix()}' {union_anom}").df()
    existing_reg_map = dict(zip(target_df["tconst"].tolist(), target_df["domestic_region"].tolist()))

    pc_frames: list[pd.DataFrame] = []
    if local_seed_dir is not None and local_seed_dir.exists():
        seed_specs = [
            (local_seed_dir / "hf_tmdb_imdb.parquet", "tconst", 1),
            (local_seed_dir / "ada_tmdb_0.parquet", "imdb_id", 2),
            (local_seed_dir / "ada_tmdb_1.parquet", "imdb_id", 2),
        ]
        for pq_p, id_c, prio in seed_specs:
            if pq_p.exists() and pq_p.stat().st_size > 1_000_000:
                sub = con.execute(f"""
                    SELECT
                        TRIM(CAST({id_c} AS VARCHAR)) AS tconst,
                        production_countries,
                        COALESCE(original_language, '') AS original_language,
                        {prio} AS prio
                    FROM '{pq_p.as_posix()}'
                    WHERE {id_c} IS NOT NULL
                      AND production_countries IS NOT NULL
                      AND TRIM(production_countries) != ''
                """).df()
                sub = sub[sub["tconst"].isin(existing_reg_map)]
                pc_frames.append(sub)
    con.close()

    resolved_rows: dict[str, tuple[str, str, str]] = {}
    if pc_frames:
        df_pc_all = pd.concat(pc_frames, ignore_index=True).sort_values("prio").drop_duplicates("tconst")
        for row in df_pc_all.itertuples(index=False):
            parts = [x.strip() for x in str(row.production_countries).split(",") if x.strip()]
            isos = [TMDB_COUNTRY_NAME_TO_ISO2[p] for p in parts if p in TMDB_COUNTRY_NAME_TO_ISO2]
            if not isos:
                continue
            ol = str(row.original_language or "").strip().lower()
            prev_c = str(existing_reg_map.get(row.tconst, ""))

            chosen = None
            lang_c = LANG_PRIMARY_ISO2.get(ol)
            if lang_c and (lang_c in isos or isos != ["US"]):
                chosen = lang_c if lang_c in isos else isos[0]
            elif ol in PLURICENTRIC_LANG_ISOS:
                valid_set = PLURICENTRIC_LANG_ISOS[ol]
                in_valid = [c for c in isos if c in valid_set]
                if in_valid:
                    chosen = prev_c if prev_c in in_valid else in_valid[0]
            if chosen is None:
                if ol == "en" and "US" in isos:
                    chosen = "US"
                elif prev_c in isos:
                    chosen = prev_c
                else:
                    chosen = isos[0]
            resolved_rows[str(row.tconst)] = (chosen, ol, "TMDB_IMDb_OpenDump")

    # Prioridad máxima: caché verificada por TMDB Official API (cubre top 2.450+ series de TV y películas)
    if CACHE_FILE.exists():
        cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        for tc, info in cache.items():
            if tc in existing_reg_map and isinstance(info, dict) and info.get("country"):
                cc = str(info["country"]).strip().upper()
                ocs = [str(x).upper() for x in (info.get("origin_countries") or []) if len(str(x)) == 2]
                if len(cc) == 2:
                    # Si es serie en inglés co-producida con US pero origin_countries empieza en GB (ej. The Crown), conservar GB
                    resolved_rows[tc] = (ocs[0] if ocs else cc, str(info.get("original_language") or ""), "TMDB_Official_API")

    if not resolved_rows:
        return pd.DataFrame()

    df_ver = pd.DataFrame(
        [(tc, v[0], v[1], v[2]) for tc, v in resolved_rows.items()],
        columns=["tconst", "verified_country", "original_language", "verification_source"],
    )
    df_ver.to_parquet(OUT_VERIFIED_COUNTRIES_PARQUET, engine="pyarrow", compression="snappy", index=False)
    print(f"[✓] Guardado {OUT_VERIFIED_COUNTRIES_PARQUET.name} ({len(df_ver):,} orígenes de producción verificados).")
    return df_ver


if __name__ == "__main__":
    seed_scratch = Path(r"C:\Users\user\.gemini\antigravity\brain\38138305-0c79-4858-a96e-84e96d1b8835\scratch")
    build_empirical_budgets_dataset(
        local_seed_dir=seed_scratch if seed_scratch.exists() else None,
        max_extra_api_calls=180,
    )
