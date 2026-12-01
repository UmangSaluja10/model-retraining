#!/usr/bin/env bash
# Run INSIDE WSL. Starts Airflow (scheduler + UI) pointing at this repo's dags/.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$HOME/churn-airflow-venv/bin/activate"

export AIRFLOW_HOME="$HOME/airflow"                       # Airflow's own db/logs, outside the repo
export AIRFLOW__CORE__DAGS_FOLDER="$PROJECT_DIR/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export PYTHONPATH="$PROJECT_DIR"

cd "$PROJECT_DIR"
echo "UI: http://localhost:8080  (username admin; password is printed below and saved in $AIRFLOW_HOME/simple_auth_manager_passwords.json.generated)"
airflow standalone
