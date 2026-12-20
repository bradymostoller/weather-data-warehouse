import json
import os
import urllib.request
from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT = "/opt/project"
VENV = "/home/airflow/pipeline-venv/bin"
DBT_FLAGS = "--target-path /tmp/dbt_target --log-path /tmp/dbt_logs"


def notify_failure(context):
    """Log the failure, and post it to Slack if a webhook URL is set."""
    ti = context["task_instance"]
    message = (f"Pipeline failure: {ti.dag_id}.{ti.task_id} "
               f"for window starting {context.get('data_interval_start')}")
    print(message)
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if url:
        req = urllib.request.Request(url, data=json.dumps({"text": message}).encode(),
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)


default_args = {
    "retries": 3,
    "retry_delay": timedelta(minutes=2),
    "retry_exponential_backoff": True,
    "execution_timeout": timedelta(minutes=20),
    "on_failure_callback": notify_failure,
}


def build_dag(dag_id: str, schedule: str, description: str) -> DAG:
    with DAG(
        dag_id=dag_id,
        description=description,
        schedule=schedule,
        start_date=datetime(2026, 12, 1),
        catchup=False,
        max_active_runs=1,
        default_args=default_args,
        tags=["weather"],
    ) as dag:

        # The run's window start (not "now") decides which UTC day to pull.
        # Re-pulling a day overwrites its files, so reruns are idempotent.
        extract = BashOperator(
            task_id="extract_to_bronze",
            bash_command=f"cd {PROJECT} && {VENV}/python -m extract.cli "
                         "--start {{ data_interval_start | ds }}",
        )

        freshness = BashOperator(
            task_id="dbt_source_freshness",
            bash_command=f"cd {PROJECT}/dbt && {VENV}/dbt source freshness {DBT_FLAGS}",
            pool="duckdb",
        )

        build = BashOperator(
            task_id="dbt_build",
            bash_command=f"cd {PROJECT}/dbt && {VENV}/dbt build {DBT_FLAGS}",
            pool="duckdb",
        )

        extract >> freshness >> build

    return dag


weather_hourly = build_dag(
    "weather_hourly", "@hourly",
    "Every hour: re-pull the current UTC day and rebuild the warehouse.",
)

weather_daily = build_dag(
    "weather_daily", "@daily",
    "One run per UTC day. Use for backfills and repairs.",
)