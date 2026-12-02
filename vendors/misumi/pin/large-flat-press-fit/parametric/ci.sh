#!/bin/bash
set -eu
P=$(dirname "$0")
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" "$1"
python3 -m runtime.parametric.native_parse "$(dirname "$P")" "$1"
python3 tools/parametric-verdict "$1/faithfulness.json"
