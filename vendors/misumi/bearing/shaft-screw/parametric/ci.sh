#!/bin/sh
set -eu
P=vendors/misumi/bearing/shaft-screw/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 tools/parametric-verdict "$1/faithfulness.json"
