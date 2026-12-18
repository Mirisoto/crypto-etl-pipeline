import logging

from extract import run_extract
from load import load_to_duckdb
from transform import run_transform

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def run_pipeline() -> None:
    """Ejecuta el pipeline ETL completo: Extract -> Transform -> Load."""
    logger.info("=== Iniciando pipeline ETL de CoinGecko ===")

    raw_file_path = run_extract()
    clean_df = run_transform(raw_file_path)
    load_to_duckdb(clean_df)

    logger.info("=== Pipeline ETL finalizado con éxito ===")


if __name__ == "__main__":
    run_pipeline()