import pandas as pd

from src.transform import transform_crypto_data


def _sample_raw_records() -> list[dict]:
    """Datos de prueba simulando la respuesta de CoinGecko (incluye un duplicado)."""
    return [
        {
            "id": "bitcoin",
            "symbol": "btc",
            "name": "Bitcoin ",
            "current_price": 90000.0,
            "market_cap": 1800000000000.0,
            "market_cap_rank": 1,
            "total_volume": 45000000000.0,
            "high_24h": 92000.0,
            "low_24h": 88000.0,
            "price_change_percentage_24h": 2.5,
            "price_change_percentage_7d_in_currency": 5.1,
        },
        {
            # Registro duplicado para comprobar que transform_crypto_data lo elimina
            "id": "bitcoin",
            "symbol": "btc",
            "name": "Bitcoin",
            "current_price": 90000.0,
            "market_cap": 1800000000000.0,
            "market_cap_rank": 1,
            "total_volume": 45000000000.0,
            "high_24h": 92000.0,
            "low_24h": 88000.0,
            "price_change_percentage_24h": 2.5,
            "price_change_percentage_7d_in_currency": 5.1,
        },
    ]


def test_transform_removes_duplicates_and_normalizes():
    df = transform_crypto_data("2026-12-18T12:00:00+00:00", _sample_raw_records())

    assert len(df) == 1
    assert df.loc[0, "symbol"] == "BTC"
    assert df.loc[0, "name"] == "Bitcoin"


def test_transform_calculates_financial_metrics():
    df = transform_crypto_data("2026-12-18T12:00:00+00:00", _sample_raw_records())

    assert df.loc[0, "price_range_24h_usd"] == 4000.0
    assert df.loc[0, "volatility_24h_pct"] == 4.55
    assert df.loc[0, "volume_to_mcap_ratio"] == 0.025
    assert not pd.isna(df.loc[0, "snapshot_date"])
    assert df.loc[0,"is_positive_24h"] == True