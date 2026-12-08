#!/bin/bash
set -eu
P=vendors/iso/bearing/deep-groove/parametric
mkdir -p "$1"
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
cp "$P/deep-groove/deep-groove.sc" "$1/deep-groove.sc.json"
python3 -m runtime.parametric.native_parse "vendors/iso/bearing/deep-groove" "$1"
