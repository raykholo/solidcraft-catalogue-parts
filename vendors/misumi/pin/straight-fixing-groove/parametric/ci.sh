#!/bin/bash
set -eu
P=vendors/misumi/pin/straight-fixing-groove/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/misumi/pin/straight-fixing-groove" "$1"
