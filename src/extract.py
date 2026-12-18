import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests

# Configuración básica de logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Constantes de configuración
COINGECKO_URL = "https://api.coingecko.com/api/v3/coins/markets"
RAW_DATA_DIR = Path("data/raw")
DEFAULT_COINS = ["bitcoin", "ethereum", "solana", "binancecoin", "cardano", "ripple", "dogecoin"]


def fetch_crypto_data(
    coins: list[str] = DEFAULT_COINS,
    vs_currency: str = "usd",
    timeout: int = 15,
) -> list[dict[str, Any]]:
    """
    Extrae datos de mercado actuales desde la API pública de CoinGecko.

    Args:
        coins: Lista de IDs de criptomonedas en CoinGecko.
        vs_currency: Divisa de referencia (ej. 'usd', 'eur').
        timeout: Tiempo máximo de espera en segundos.

    Returns:
        Lista de diccionarios con los datos crudos de cada moneda.
    """
    params = {
        "vs_currency": vs_currency,
        "ids": ",".join(coins),
        "order": "market_cap_desc",
        "per_page": len(coins),
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h,7d",
    }

    logger.info("Solicitando datos de %d monedas a CoinGecko...", len(coins))

    try:
        response = requests.get(COINGECKO_URL, params=params, timeout=timeout)
        response.raise_for_status()
        data = response.json()

        if not data:
            raise ValueError("La API devolvió una lista vacía.")

        logger.info("Extracción completada: %d registros recibidos.", len(data))
        return data

    except requests.exceptions.HTTPError as http_err:
        logger.error("Error HTTP al consultar CoinGecko: %s", http_err)
        raise
    except requests.exceptions.RequestException as req_err:
        logger.error("Error de conexión al consultar CoinGecko: %s", req_err)
        raise


def save_raw_data(data: list[dict[str, Any]], output_dir: Path = RAW_DATA_DIR) -> Path:
    """
    Guarda los datos crudos en formato JSON con marca de tiempo UTC.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    file_path = output_dir / f"coingecko_raw_{today_str}.json"

    payload = {
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
        "record_count": len(data),
        "data": data,
    }

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    logger.info("Datos crudos guardados en: %s", file_path)
    return file_path


def run_extract() -> Path:
    """Orquesta la fase de extracción."""
    raw_data = fetch_crypto_data()
    return save_raw_data(raw_data)


if __name__ == "__main__":
    run_extract()