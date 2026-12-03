# AG parametric form

This is AG's own model, not the EG/HG/RG straight-guideway model. The same
crossed-rail topology function emits numeric Python commands or symbolic
parameter expressions. Twenty configuration rows cover the five published
block types and independent R/T mounting of the X/Y rails. Catalogue tables
are copied into this package by `build.py --package-only`.

The model has independent `x_length` and `y_length` parameters. Suppressed
alternatives select counterbored or tapped rail holes and the block's M5/M6
thread and two/five-point side patterns. Preload and precision affect nominal
metadata only. One crossing block is supported; special E parts, accessories,
nonstandard end distances and multiple crossing blocks are explicitly refused.

`ci.sh OUTDIR` builds the model, resolves every fixture through Rhai, inserts
its configuration, runs the original dimensional check, compares against the
Python part and records length rebuilds. `tools/parametric-verdict` judges the
result without tolerance changes. Real geometry and insertion results await
the maintainer's SolidCraft run; no equality result is fabricated here.

This repository's legacy `tools/export-package` exports only generators with
format-1 export descriptions; the HG reference has no such description either.
AG's package is the format-2 `ag-guideway/` folder and its generated tables and
manifest. `ci.sh` writes `package-files.json` including the built model after
SolidCraft has run. The published index remains gated on Checked results.
