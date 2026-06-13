from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys

sys.path.append("/opt/airflow/scripts")

from compute_features import compute_and_store

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="compute_stock_features",
    default_args=default_args,
    description="Compute technical indicators from raw price data",
    start_date=datetime(2026, 6, 1),
    schedule_interval="*/5 * * * *",
    catchup=False,
    tags=["features", "stocks"],
) as dag:

    compute_task = PythonOperator(
        task_id="compute_and_store_features",
        python_callable=compute_and_store,
    )