import logging
from pathlib import Path

import duckdb
import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

DB_PATH = Path("data/processed/crypto_market.duckdb")


def load_to_duckdb(df: pd.DataFrame, db_path: Path = DB_PATH) -> None:
    """
    Carga el DataFrame limpio en una tabla SQL de DuckDB usando carga incremental
    (si ya existen datos de esa moneda para ese día, los actualiza sin duplicar).
    """
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(db_path)) as conn:
        # 1. Crear la tabla si no existe (con clave primaria compuesta para evitar duplicados)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS crypto_market_daily (
                coin_id VARCHAR,
                symbol VARCHAR,
                name VARCHAR,
                price_usd DOUBLE,
                market_cap_usd DOUBLE,
                market_cap_rank INTEGER,
                volume_24h_usd DOUBLE,
                high_24h_usd DOUBLE,
                low_24h_usd DOUBLE,
                price_change_24h_pct DOUBLE,
                price_change_7d_pct DOUBLE,
                price_range_24h_usd DOUBLE,
                volatility_24h_pct DOUBLE,
                volume_to_mcap_ratio DOUBLE,
                extracted_at_utc TIMESTAMPTZ,
                snapshot_date DATE,
                PRIMARY KEY (coin_id, snapshot_date)
            )
        """)

        # 2. Registrar el DataFrame temporalmente y hacer UPSERT (INSERT OR REPLACE)
        conn.register("clean_df", df)
        conn.execute("""
            INSERT OR REPLACE INTO crypto_market_daily
            SELECT
                coin_id,
                symbol,
                name,
                price_usd,
                market_cap_usd,
                market_cap_rank,
                volume_24h_usd,
                high_24h_usd,
                low_24h_usd,
                price_change_24h_pct,
                price_change_7d_pct,
                price_range_24h_usd,
                volatility_24h_pct,
                volume_to_mcap_ratio,
                extracted_at_utc,
                snapshot_date
            FROM clean_df
        """)

        total_rows = conn.execute("SELECT COUNT(*) FROM crypto_market_daily").fetchone()[0]
        logger.info("Carga completada en %s. Total de registros históricos: %d", db_path, total_rows)