#!/bin/bash
set -eu
P="vendors/misumi/lg/linear-guide-standard-low/parametric"
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/lg/linear-guide-standard-low" "$1"
