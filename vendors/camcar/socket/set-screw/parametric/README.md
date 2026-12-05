# Parameter-driven catalogue form

Run `bash parametric/ci.sh OUTPUT` from the repository root (with the generator's full path).
Use an output directory under `.lane/`. The builder creates one screw package with suppressed point/drive alternatives;
all dimensions across the alternatives are named parameters and catalogue configuration rows.
Coordinates are exported without rounding. Thread selections use runtime/parametric/thread_table.py.
A thread face selection remains literal as required by the host API; its reference must survive rebuilds.

The Rhai resolver uses compiled catalogue rows, including the explicit rejection battery. Lengths
over six inches use the catalogue's one-inch increment and coordinate slopes derived at seven and
eight inches. Changing configurations applies all parameter values atomically. run_codes.py measures
independent Python and parametric builds and writes the shared faithfulness format; ci.sh invokes
tools/parametric-verdict without changing its criteria. Model files and results are CI artifacts.

No SolidCraft or Rhai result is claimed before this harness runs.
