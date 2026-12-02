#!/bin/bash
set -eu
P=vendors/misumi/bearing/lightweight-t-shape/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
