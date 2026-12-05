#!/bin/bash
# usage: ci.sh OUTDIR   (repo root; SC_CLI and RHAI_RUN set): build the parametric design, run every code both ways, write OUTDIR/faithfulness.json
set -eu; P=vendors/misumi/lhb/block-single/parametric; O=$1; mkdir -p "$O"
python3 $P/build.py
python3 $P/run_codes.py --out "$O"
python3 $P/faithfulness.py "$O/results.json" "$O/faithfulness.json"
python3 -m runtime.parametric.kit package-files vendors/misumi/lhb/block-single/parametric/block-single "$O/package-files.json"

python3 -m runtime.parametric.native_parse "vendors/misumi/lhb/block-single" "$1"
