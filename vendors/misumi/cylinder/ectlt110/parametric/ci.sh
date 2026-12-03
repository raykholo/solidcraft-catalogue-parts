#!/bin/bash
set -eu
P=vendors/misumi/cylinder/ectlt110/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 "$P/faithfulness.py" "$1/results.json" "$1/faithfulness.json"
