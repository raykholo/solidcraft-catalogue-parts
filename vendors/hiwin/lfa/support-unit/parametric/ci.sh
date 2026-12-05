#!/bin/bash
set -eu
P=vendors/hiwin/lfa/support-unit/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/verify.py" "$O/results.json"
PYTHONPATH=. python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/support-unit" "$O/package-files.json"

python3 -m runtime.parametric.native_parse "vendors/hiwin/lfa/support-unit" "$O"
