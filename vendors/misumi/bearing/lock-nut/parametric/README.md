# Parametric package

`tools/export-package --parametric <generator-folder>` calls `pkgfiles.py` to export the catalogue tables and per-row provenance into the native `solidcraft-generator/2` package. `build.py` builds its configured model with SolidCraft. Nuts and screws are discrete configurations; spacers use one ring with a live length parameter. Every catalogue row and material variant is retained.

`ci.sh OUTDIR` builds the model, runs all codes through the shared Rhai/Python insertion and spec-check harness, and writes faithfulness.json for tools/parametric-verdict. The spacer proof includes saved-model length rebuilds and an out-of-range probe. Cosmetic thread picks remain literal and thread designations come from catalogue rows. No verdict is claimed before these commands execute on a worker.
