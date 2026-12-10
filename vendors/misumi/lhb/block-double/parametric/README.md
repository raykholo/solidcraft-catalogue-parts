# Parametric form

`block-double/` is the package (generator.toml, generator.rhai written by hand, tables written by `build.py`; `block-double.sc` is built by `build.py` with
SolidCraft). One model driven by user parameters, one configuration row per bearing; the free parameters are the height `hc`, the width `bt`,
the chamfer `cc`, loose parts `nl` and the material type `mtype`, limited by rules. `ci.sh OUTDIR` builds it, runs every code of `../codes.txt` both
ways and writes `OUTDIR/faithfulness.json`. No geometry or faithfulness result is claimed before that run.
