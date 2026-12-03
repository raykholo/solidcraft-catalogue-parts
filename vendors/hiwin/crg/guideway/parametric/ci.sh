#!/bin/bash
# usage: ci.sh OUTDIR   (repo root; SC_CLI and RHAI_RUN set): build the parametric design, run every code both ways, write OUTDIR/faithfulness.json
set -eu; P=vendors/hiwin/crg/guideway/parametric; G=vendors/hiwin/guideway-parametric; O=$1; mkdir -p "$O"
python3 $G/gw_build.py CRG $P "$O/build"
cp $P/crg-guideway/crg-guideway.sc "$O/crg-guideway.sc.json"         # the model (a zip), kept with the other artifacts
python3 $G/gw_harness.py CRG $P "$O/harness"
cp "$O/harness/report.json" "$O/harness/rebuild.json" "$O/build/build.json" "$O/"
python3 $G/gw_faith.py CRG "$O/harness" "$O/faithfulness.json"

python3 -m runtime.parametric.links "vendors/hiwin/crg/guideway" "$O"

python3 -m runtime.parametric.native_parse "vendors/hiwin/crg/guideway" "$O"

python3 -m runtime.parametric.adoption "vendors/hiwin/crg/guideway" "$O"
