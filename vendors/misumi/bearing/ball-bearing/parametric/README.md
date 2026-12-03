# Parametric bearing envelope

`build.py` creates one model with named bore, outside diameter, width and flange
parameters, and configuration rows from the source table. A suppression rule
switches the flange. `ball-bearing/generator.rhai` resolves exact order codes
using its packaged table and rejects unavailable or unlisted combinations.
The field template treats the vendor ordering code as a text choice validated
by table membership; it does not infer sizes from bearing numbers.

Run `ci.sh OUT` on a SolidCraft worker. The shared harness compares every code
in both forms, including all rejection messages, checks every nominal envelope,
round-trips ordering codes and switches plain/flanged and steel/POM rows on a
saved model. It writes the unmodified shared faithfulness verdict schema.
No successful geometry or faithfulness result is claimed before CI runs.
