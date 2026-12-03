# PG parametric form

`build_pg.py` opts the PG tables into the shared guideway builder without changing the original series registry. The PG extension adds W1 x L2 read-head envelopes, controlled by a separate `sensor_blocks` parameter. Approximate head height is explicitly named and excluded from dimensional checks.

Run `bash vendors/hiwin/pg/guideway/parametric/ci.sh OUTPUT` on a SolidCraft worker. It builds the configuration model, compares every ordering-code fixture through the shared proof harness, exercises length/block/sensor-count rebuilds, writes a faithfulness verdict input, and probes native parsing.

`test_runtime.py` generates package tables and compares Python/Rhai fixture acceptance, exact rejection messages, row selection, parameter values, round trips and all 450 supported cable selections. The package manifest and tables have been generated. Runtime execution and the geometry verdict remain pending on the pushed draft. No identical claim is made.

Rail screws belong to the appearance build only. Python inserts each screw independently, while this steel-only model and Python `appearance=False` both omit them. The offline runtime test checks this separation and the full builder's per-hole placement and finish assignment.
