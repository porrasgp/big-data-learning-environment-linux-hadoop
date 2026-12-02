#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/projects}"
cd "$PROJECT_DIR"

spark-submit App.py
