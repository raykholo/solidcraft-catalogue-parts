#!/bin/bash
set -eu
P=vendors/hiwin/pg/guideway/parametric
mkdir -p "$1"
python3 "$P/build_pg.py" "$1/build"
python3 "$P/proof.py" "$1"

python3 -m runtime.parametric.native_parse "vendors/hiwin/pg/guideway" "$1"
