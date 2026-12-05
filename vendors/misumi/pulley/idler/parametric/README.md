# Configuration-driven idlers

`build.py --tables-only` writes the runtime manifest and CSVs without SolidCraft.
`build.py` additionally builds `idler/idler.sc` with a fixed feature graph: the
pulley, flanges, bearing seats and annuli, and sixty independently suppressed
tooth-groove cuts. Row parameters and suppression rules select the catalogue
combination. Every numeric dimension comes from source tables or a documented
appearance derivation. Row provenance is retained without claiming review.

Rhai resolves codes by exact row lookup and supplies metadata matching Python.
The shared harness checks every source row both ways, compares refusals, spec
checks, bodies, faces, bounds, volume and area, and switches configurations
across tooth counts, bearing counts and flat/flanged layouts. The parametric
spec object is reconstructed from the exported runtime CSV, not the Python
parser. `ci.sh OUTDIR` also invokes the native parser capability checks.

`runtime/package_export/misumi_pulley_idler.py` describes the data-only v1
package. `tools/test-parametric-runtime` checks source-row coverage, rejections
and Python/package command parity. Exporting the published v1 package requires
Checked results; that repository gate is unchanged. Apply
`tools/parametric-verdict` to CI's faithfulness.json; no difference is waived.
