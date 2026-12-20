FROM apache/airflow:3.4.1

# A separate virtual environment for the pipeline, so dbt's dependencies
# can't conflict with Airflow's own.
RUN python -m venv /home/airflow/pipeline-venv \
 && /home/airflow/pipeline-venv/bin/pip install --no-cache-dir \
      "duckdb==2.0.1" \
      "dbt-core==1.12.8" \
      "dbt-duckdb==1.12.0" \
      "requests==2.34.2" \
      "pyyaml==6.0.5"