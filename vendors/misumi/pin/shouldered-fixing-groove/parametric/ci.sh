#!/bin/bash
set -eu
P=vendors/misumi/pin/shouldered-fixing-groove/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/misumi/pin/shouldered-fixing-groove" "$1"
