# Timing pulley parametric proof

One expression-driven model supplies the same named pulley and keyless-bushing
bodies as the Python form. Its geometry uses the same feature constructor;
ordering resolution runs independently in Rhai over generated catalogue tables.
The tables separate geometry, bore-dependent dimensions, material/finish and
availability. No dimension is encoded in the resolver script.

The fixed groove-feature alternatives permit tooth-count rebuilds using the
published catalogue count range. Configuration suppression and rules activate
exactly the selected count. The resolver validates complete catalogue ordering
combinations. Ordinary numeric edits have global range enforcement; they do not
substitute for a fresh validated ordering selection when topology or bore
specification changes.

Ordering text parameters preserve the canonical field values for round trips.
Standard mounting bores use the expression `bore`, so the documented H12 to H13
rebuild updates the physical bore. Material, profile, width and shape changes
should be made through another resolved selection, which supplies all dependent
parameters atomically.

`prepare.py` writes the offline row sweep and resolver CSVs and invokes the
repository provenance/export/index tools. `build.py` builds the .sc model on a
SolidCraft worker. `run_codes.py` uses the shared harness and checks both forms,
then `faithfulness.py` converts the actual measurements with the shared strict
verdict schema. No pass or geometry equivalence is asserted before that run.

CI calls the normal link and native-parser proofs. The link fixture changes a
standard round bore and rejects an out-of-range bore on supporting hosts.
Unsupported hosts keep the shared runtime's capability-dependent blocked record.
The generator README and manifest list the same appearance limits for both forms.
