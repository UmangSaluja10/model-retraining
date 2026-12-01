"""
churn_retraining_dag.py

A small Airflow DAG that automates the existing retraining flow:

    check_data_files  ->  run_retraining  ->  summarize_result

It does not change any project code. It just calls what is already there
(`python -m src.retraining`) from the project root, so MLflow, the quality
gate and the registry behave exactly as when you run it by hand.
"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Airflow 3 moved these imports; fall back to the Airflow 2 locations.
try:
    from airflow.sdk import DAG
    from airflow.providers.standard.operators.bash import BashOperator
    from airflow.providers.standard.operators.python import PythonOperator
except ImportError:
    from airflow import DAG
    from airflow.operators.bash import BashOperator
    from airflow.operators.python import PythonOperator

# dags/ sits directly inside the project root.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RETRAINING_DATA_DIR = PROJECT_ROOT / "data" / "retraining"
REPORT_PATH = PROJECT_ROOT / "models" / "retraining" / "retraining_report.json"
REQUIRED_FILES = ["historical.csv", "batch_001.csv", "batch_002.csv"]


def check_data_files():
    """Fail early (and clearly) if the simulated batches are missing."""
    missing = [
        name for name in REQUIRED_FILES
        if not (RETRAINING_DATA_DIR / name).exists()
    ]
    if missing:
        raise FileNotFoundError(
            f"Missing files in {RETRAINING_DATA_DIR}: {missing}"
        )
    print("All retraining data files found.")


def summarize_result():
    """Read the report written by src/retraining.py and log the decision."""
    report = json.loads(REPORT_PATH.read_text())
    gate = report["quality_gate"]
    print("Baseline :", report["baseline_metrics"])
    print("Candidate:", report["candidate_metrics"])
    print("Quality gate:", gate)
    print(
        "DECISION:",
        "candidate approved and registered as challenger"
        if gate["candidate_approved"]
        else "baseline kept",
    )


with DAG(
    dag_id="churn_retraining",
    description="Retrain churn model, apply quality gate, register challenger",
    start_date=datetime(2026, 1, 1),
    schedule=None,          # manual trigger; change to "@weekly" to automate
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=1)},
    tags=["mlops", "churn"],
) as dag:

    check_data = PythonOperator(
        task_id="check_data_files",
        python_callable=check_data_files,
    )

    # sys.executable = the Python running Airflow, i.e. the venv that has
    # mlflow / scikit-learn installed. cwd makes `-m src.retraining` work.
    retrain = BashOperator(
        task_id="run_retraining",
        bash_command=f'"{sys.executable}" -m src.retraining',
        cwd=str(PROJECT_ROOT),
    )

    summarize = PythonOperator(
        task_id="summarize_result",
        python_callable=summarize_result,
    )

    check_data >> retrain >> summarize