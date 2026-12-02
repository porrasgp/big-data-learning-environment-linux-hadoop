#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="${PROJECT_DIR:-/opt/airflow/projects}"
cd "$PROJECT_DIR"

python3 xlsx_to_hdfs_pipeline.py
