#!/bin/bash
set -eu
P=vendors/misumi/cable/low-noise-carrier/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/misumi/cable/low-noise-carrier" "$1"
