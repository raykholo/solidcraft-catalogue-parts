# Parametric form

Build with `build.py`; `ci.sh` runs every code through the independent Rhai resolver and Python reference, applies the same spec check, and writes faithfulness.json for tools/parametric-verdict. No verdict is claimed before CI executes it. Configuration rows select a size and a set or single block. The resolver supplies length, hole count and symmetric end distance from the cited interval table. After changing length, resolve the ordering code again to update hole count and end distance together. Rail raceways and the flange outline are approximate in both forms.
