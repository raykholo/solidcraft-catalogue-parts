#!/bin/bash
set -eu
P=$(dirname "$0")
O=$1
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/bearing/outer-ring-spacer" "$1"
