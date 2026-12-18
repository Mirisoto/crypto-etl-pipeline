import json
import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

RAW_DATA_DIR = Path("data/raw")


def get_latest_raw_file(raw_dir: Path = RAW_DATA_DIR) -> Path:
    """Busca el archivo JSON crudo más reciente en data/raw/."""
    json_files = sorted(raw_dir.glob("coingecko_raw_*.json"))
    if not json_files:
        raise FileNotFoundError(f"No se encontraron archivos JSON en {raw_dir}")
    return json_files[-1]


def load_raw_json(file_path: Path) -> tuple[str, list[dict]]:
    """Carga el JSON crudo y devuelve la fecha de extracción y los registros."""
    with open(file_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return payload["extracted_at_utc"], payload["data"]


def transform_crypto_data(extracted_at: str, raw_records: list[dict]) -> pd.DataFrame:
    """
    Limpia los datos crudos de CoinGecko, tipa columnas y calcula métricas financieras.
    """
    df = pd.DataFrame(raw_records)

    # Selección de columnas relevantes
    columns_map = {
        "id": "coin_id",
        "symbol": "symbol",
        "name": "name",
        "current_price": "price_usd",
        "market_cap": "market_cap_usd",
        "market_cap_rank": "market_cap_rank",
        "total_volume": "volume_24h_usd",
        "high_24h": "high_24h_usd",
        "low_24h": "low_24h_usd",
        "price_change_percentage_24h": "price_change_24h_pct",
        "price_change_percentage_7d_in_currency": "price_change_7d_pct",
    }

    # Filtramos solo las columnas que existan en el JSON
    available_cols = [c for c in columns_map if c in df.columns]
    df = df[available_cols].rename(columns=columns_map)

    # Normalización de texto
    df["symbol"] = df["symbol"].str.upper().str.strip()
    df["name"] = df["name"].str.strip()

    # Asegurar tipos numéricos (si algún valor viene mal, pasa a NaN)
    numeric_cols = [
        "price_usd",
        "market_cap_usd",
        "volume_24h_usd",
        "high_24h_usd",
        "low_24h_usd",
        "price_change_24h_pct",
        "price_change_7d_pct",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Eliminar duplicados por coin_id y filas sin precio
    df = df.drop_duplicates(subset=["coin_id"]).dropna(subset=["price_usd"])

    # --- Métricas calculadas (Feature Engineering) ---
    # 1. Rango de precio en 24h (máximo - mínimo)
    df["price_range_24h_usd"] = (df["high_24h_usd"] - df["low_24h_usd"]).round(4)

    # 2. Volatilidad intradía aproximada (%)
    df["volatility_24h_pct"] = (
        (df["price_range_24h_usd"] / df["low_24h_usd"]) * 100
    ).round(2)

    # 3. Ratio de liquidez (Volumen 24h / Market Cap)
    df["volume_to_mcap_ratio"] = (
        df["volume_24h_usd"] / df["market_cap_usd"]
    ).round(4)

    # 4. Rango precio 24h
    df["is_positive_24h"] = df["price_change_24h_pct"] > 0

    # Metadatos de fecha para el histórico en SQL
    extracted_dt = pd.to_datetime(extracted_at, utc=True)
    df["extracted_at_utc"] = extracted_dt
    df["snapshot_date"] = extracted_dt.date()

    logger.info("Transformación completada: %d registros limpios.", len(df))
    return df


def run_transform(file_path: Path | None = None) -> pd.DataFrame:
    """Orquesta la fase de transformación."""
    target_file = file_path or get_latest_raw_file()
    logger.info("Transformando archivo: %s", target_file)
    extracted_at, raw_records = load_raw_json(target_file)
    return transform_crypto_data(extracted_at, raw_records)


if __name__ == "__main__":
    clean_df = run_transform()
    print(clean_df[["symbol", "price_usd", "volatility_24h_pct", "volume_to_mcap_ratio","is_positive_24h"]])