#!/bin/bash
# Start the MoF Media Monitor. First run creates a virtual environment and installs packages.
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt
fi
[ -f .env ] || cp .env.example .env
open "http://localhost:${PORT:-8050}" 2>/dev/null &
exec .venv/bin/python app.py
