#!/bin/bash
# usage: ci.sh OUTDIR   (repo root; SC_CLI and RHAI_RUN set): build the parametric design, run every code both ways, write OUTDIR/faithfulness.json
set -eu; P=vendors/misumi/sth/pilot-flanged-shaft-support/parametric; O=$1; mkdir -p "$O"
python3 $P/build.py
python3 $P/run_codes.py --out "$O"

# Optional link proof: release CLIs retain the legacy verdict unchanged.
python3 -m runtime.parametric.links "vendors/misumi/sth/pilot-flanged-shaft-support" "$O"

python3 -m runtime.parametric.native_parse "vendors/misumi/sth/pilot-flanged-shaft-support" "$O"

python3 -m runtime.parametric.adoption "vendors/misumi/sth/pilot-flanged-shaft-support" "$O"
