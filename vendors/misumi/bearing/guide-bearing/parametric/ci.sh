#!/bin/bash
set -eu
P=vendors/misumi/bearing/guide-bearing/parametric
O=$1
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$O"
python3 -m runtime.parametric.native_parse vendors/misumi/bearing/guide-bearing "$O"
python3 tools/parametric-verdict "$O/faithfulness.json"
