#!/bin/bash
set -eu
P=vendors/misumi/pin/socket-lock-nut-pin/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"

python3 -m runtime.parametric.native_parse "vendors/misumi/pin/socket-lock-nut-pin" "$1"
