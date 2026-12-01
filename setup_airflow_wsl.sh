#!/usr/bin/env bash
# Run INSIDE WSL (Ubuntu). One-time setup of Airflow for this project.
# Usage:  bash setup_airflow_wsl.sh
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$HOME/churn-airflow-venv"      # Linux filesystem = fast and reliable
AIRFLOW_VERSION="${AIRFLOW_VERSION:-3.4.0}"

PY="${PYTHON_BIN:-python3}"
PY_VER="$($PY -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')"
echo "Using $PY ($PY_VER), Airflow $AIRFLOW_VERSION"

$PY -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"
pip install --upgrade pip

# 1) Airflow, pinned with Airflow's official constraints for this Python version
CONSTRAINT="https://raw.githubusercontent.com/apache/airflow/constraints-${AIRFLOW_VERSION}/constraints-${PY_VER}.txt"
pip install "apache-airflow==${AIRFLOW_VERSION}" --constraint "$CONSTRAINT"

# 2) Project dependencies (mlflow, scikit-learn, ...) without the constraints
pip install -r "$PROJECT_DIR/requirements.txt"

echo
echo "Done. Start Airflow with:  bash run_airflow_wsl.sh"
