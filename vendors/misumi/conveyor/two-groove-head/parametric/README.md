# Parametric conveyor

`build.py` builds one saved native model, driven by named dimension parameters.
Each catalogue example becomes a configuration row. Optional motor and belt
bodies use feature suppression. Tables retain the original source and page.
The Rhai resolver reads its own package table; the spec harness reconstructs
its reference part from that result and compares with the Python build.

Run `ci.sh OUTDIR` with SolidCraft and Rhai available. The unmodified verdict
tool must confirm identical geometry. No results or faithfulness claim exist yet.
