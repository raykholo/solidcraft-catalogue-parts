#!/bin/bash
set -eu
P=vendors/camcar/socket/shoulder-screw/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/camcar/socket/shoulder-screw" "$1"
