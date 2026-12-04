#!/bin/bash
set -eu
P=vendors/misumi/cable/closed-carrier/parametric
python3 "$P/build.py"
python3 "$P/run_codes.py" --out "$1"
