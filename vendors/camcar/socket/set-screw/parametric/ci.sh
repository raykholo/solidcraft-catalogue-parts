#!/bin/bash
set -eu
P=$(cd "$(dirname "$0")" && pwd)
O=$1
mkdir -p "$O"
export TMPDIR="$O"
python3 "$P/build.py" --out "$O/packages"
python3 "$P/run_codes.py" --packages "$O/packages" --out "$O/results"
cp "$O/results/faithfulness.json" "$O/faithfulness.json"
python3 tools/parametric-verdict "$O/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/camcar/socket/set-screw" "$1"
