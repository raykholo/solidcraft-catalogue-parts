# Parametric catalogue family

`build.py --package-only` regenerates the portable manifest, cited tables and Rhai resolver from this family’s source tables. `build.py` also creates the expression-driven SolidCraft model with one configuration per ordering type and size. Table dimensions have fixed-value rules; free P, W and L have the printed ranges, increments and bore-dependent length limit. Fixed-length families retain their printed selections.

`ci.sh OUTDIR` builds every fixture through both forms, runs the geometric spec checks, switches saved configurations, edits a saved free parameter where applicable, and exercises the native parser when supported. The shared verdict tool determines equality without family-specific tolerance changes. No measured parity is claimed before this run.

The data-only export description is registered in runtime/package_export. Both package publication and index entries retain the repository’s Checked gate.
