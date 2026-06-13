from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys

sys.path.append("/opt/airflow/scripts")

from fetch_prices import fetch_and_store

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="fetch_stock_prices",
    default_args=default_args,
    description="Fetch 1-minute OHLCV data for tracked tickers",
    start_date=datetime(2026, 6, 1),
    schedule_interval="*/5 * * * *",  # every 5 minutes
    catchup=False,
    tags=["ingestion", "stocks"],
) as dag:

    fetch_task = PythonOperator(
        task_id="fetch_and_store_prices",
        python_callable=fetch_and_store,
    )