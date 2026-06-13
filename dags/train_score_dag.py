from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import sys

sys.path.append("/opt/airflow/scripts")

from train_and_score import train_and_score

default_args = {
    "owner": "airflow",
    "retries": 1,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="train_score_risk",
    default_args=default_args,
    description="Train volatility classifier and score latest data",
    start_date=datetime(2026, 6, 1),
    schedule_interval="*/5 * * * *",
    catchup=False,
    tags=["ml", "risk", "stocks"],
) as dag:

    train_score_task = PythonOperator(
        task_id="train_and_score",
        python_callable=train_and_score,
    )