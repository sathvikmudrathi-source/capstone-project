#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=========================================="
echo "  Chicago Crime Capstone Web Application"
echo "=========================================="

if [ ! -x ".venv/bin/python" ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv .venv
fi

echo "Installing required packages..."
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [ ! -f "data/chicago_crime_dataset.csv" ]; then
  echo
  echo "WARNING: data/chicago_crime_dataset.csv is missing."
  echo "Copy the original CSV into the data folder."
  echo
fi

.venv/bin/python start_app.py
