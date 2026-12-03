#!/bin/bash
set -eu
P=vendors/misumi/conveyor/timing-belt-dual-built-in-70/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 "$P/faithfulness.py" "$1/results.json" "$1/faithfulness.json"
python3 -m runtime.parametric.native_parse "vendors/misumi/conveyor/timing-belt-dual-built-in-70" "$1"
