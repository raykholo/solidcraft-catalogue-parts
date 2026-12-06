#!/bin/bash
set -eu
P=vendors/nema/stepper/frame/parametric
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
python3 -m runtime.parametric.native_parse "vendors/nema/stepper/frame" "$1"
