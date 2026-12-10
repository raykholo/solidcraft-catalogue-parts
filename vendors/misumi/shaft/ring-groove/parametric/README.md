# Parametric form

`build.py` copies the cited tables into `ring-groove/tables` and builds one native model, `ring-groove/shaft.sc`, whose sections,
taps or grooves are driven by user parameters. `ring-groove/generator.rhai` resolves an ordering code independently of the Python
parser (the same script in each Economy stepped or grooved shaft folder).

`run_codes.py --out DIR` runs every `codes.txt` code both ways (`--rhai-only` needs no SolidCraft) and writes
`faithfulness.json` for `tools/parametric-verdict`. `ci.sh DIR` builds, compares and exports the package.
