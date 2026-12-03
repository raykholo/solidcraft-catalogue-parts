#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 build.py
python3 run_codes.py --out results
python3 faithfulness.py results/results.json faithfulness.json
