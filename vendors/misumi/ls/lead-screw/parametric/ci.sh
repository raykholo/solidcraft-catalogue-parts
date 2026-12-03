#!/bin/bash
set -eu
P=vendors/misumi/ls/lead-screw/parametric
O=$1
mkdir -p "$O" .lane
export TMPDIR="$PWD/.lane"
export PYTHONDONTWRITEBYTECODE=1
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files "$P/ls-lead-screw" "$O/package-files.json"
python3 -m runtime.parametric.links vendors/misumi/ls/lead-screw "$O"
python3 -m runtime.parametric.native_parse vendors/misumi/ls/lead-screw "$O"
