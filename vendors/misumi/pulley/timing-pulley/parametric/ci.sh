#!/bin/sh
set -eu
mkdir -p .lane/tmp
export TMPDIR="$PWD/.lane/tmp"
export PYTHONPYCACHEPREFIX="$PWD/.lane/pycache"
P=vendors/misumi/pulley/timing-pulley/parametric
O=$1
mkdir -p "$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 "$P/faithfulness.py" "$O/results.json" "$O/faithfulness.json"
cp "$P/timing-pulley/timing-pulley.sc" "$O/timing-pulley.sc.json"
python3 -m runtime.parametric.links vendors/misumi/pulley/timing-pulley "$O"
python3 -m runtime.parametric.native_parse vendors/misumi/pulley/timing-pulley "$O"
