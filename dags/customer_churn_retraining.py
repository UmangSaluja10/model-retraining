from pathlib import Path
import sys

from datetime import datetime, timezone
from airflow.sdk import dag, task


# Project root = the folder that contains dags/ (works on any machine/OS).
PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dag(
    dag_id="customer_churn_retraining",
    schedule=None,  # Manual trigger while we test
    start_date=datetime(2026, 1, 1, tzinfo=timezone.utc),
    catchup=False,
    tags=["mlops", "customer-churn"],
)
def customer_churn_retraining():

    @task
    def run_retraining():
        # Make the project package importable from its root folder.
        sys.path.insert(0, str(PROJECT_ROOT))

        # Import inside the task so the DAG parser doesn't need to load
        # the project's ML dependencies just to discover the DAG.
        from src.retraining import run_retraining_experiment

        # Runs the existing workflow: evaluate, log, and register
        # a passing candidate as challenger. It does not promote champion.
        run_retraining_experiment()

    run_retraining()


customer_churn_retraining()