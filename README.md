# Automated Crypto Market ETL Pipeline

![Daily Crypto ETL Pipeline](https://github.com/Mirisoto/crypto-etl-pipeline/actions/workflows/daily_etl.yml/badge.svg)

End-to-end automated ETL pipeline built with **Python**, **DuckDB**, and **GitHub Actions**. It extracts daily cryptocurrency market data from the public CoinGecko API, cleans and enriches the dataset with financial metrics, validates data quality with automated tests, and loads the results incrementally into an analytical SQL database.

## Architecture

```text
CoinGecko REST API ──▶ Extract (Python) ──▶ Transform (Pandas) ──▶ Load (DuckDB SQL)
                           │                      │                        │
                      data/raw/*.json      Pytest Quality Checks    Incremental Upsert
                                                                    (No Duplicates)
```

## Tech Stack
* **Language:** Python 3.11
* **Data Manipulation:** Pandas
* **Database / SQL:** DuckDB (analytical embedded SQL)
* **Testing & Data Quality:** Pytest
* **Orchestration & CI/CD:** GitHub Actions (scheduled daily at 08:00 UTC)

## Key Engineering Features
* **Modular ETL design:** Clear separation of concerns across `extract.py`, `transform.py`, `load.py`, and `main.py`.
* **Idempotent incremental loads:** Uses a composite primary key `(coin_id, snapshot_date)` with `INSERT OR REPLACE` so re-running the pipeline on the same day never creates duplicate rows.
* **Feature engineering:** Computes daily price range (`price_range_24h_usd`), intraday volatility (`volatility_24h_pct`), and liquidity ratio (`volume_to_mcap_ratio`).
* **Automated quality gates:** Pytest runs before every pipeline execution in GitHub Actions to verify deduplication, normalization, and metric calculations.

## Project Structure

```text
crypto-etl-pipeline/
├── .github/workflows/daily_etl.yml   # Daily CI/CD schedule & automated DB commit
├── data/
│   ├── raw/                          # Raw JSON snapshots (ignored in Git)
│   └── processed/                    # Persistent DuckDB database
├── src/
│   ├── extract.py                    # CoinGecko API ingestion & error handling
│   ├── transform.py                  # Cleaning, typing & financial metrics
│   ├── load.py                       # Idempotent SQL upsert into DuckDB
│   └── main.py                       # Pipeline orchestrator
├── tests/
│   └── test_transform.py             # Unit & data quality tests
└── requirements.txt
```

## How to Run Locally

```bash
# 1. Clone the repository
git clone [https://github.com/Mirisoto/crypto-etl-pipeline.git](https://github.com/TU_USUARIO/crypto-etl-pipeline.git)
cd crypto-etl-pipeline

# 2. Create and activate virtual environment
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1 | Mac/Linux: source venv/bin/activate

# 3. Install dependencies
python -m pip install -r requirements.txt

# 4. Run tests and execute the pipeline
python -m pytest
python src/main.py
```
