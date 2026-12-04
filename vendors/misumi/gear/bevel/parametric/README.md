# MISUMI bevel parametric package

`build.py --prepare` exports v2 manifest, catalogue tables and configuration defaults without SolidCraft. `build.py` builds the expression-driven model and a package-file inventory. Both use `runtime.package_export.export_parametric`; source tables remain authoritative.

`ci.sh OUTDIR` builds the package, resolves every codes.txt line through field templates and Rhai, inserts the selected configuration with overrides, runs the Python dimension checker on each form, switches configuration rows in both directions, and writes faithfulness.json for tools/parametric-verdict. No verdict has been weakened. Model results, rendered previews and checked status await CI.

The part used for parametric dimension checks is reconstructed from the resolver result and package tables, without calling the Python ordering parser. Rack length, hole positions, count and end-tap controls are parameter overrides. Bevel selections are finite catalogue configuration rows. Optional features have explicit suppression rules.

Tooth roots and bevel tooth surfaces remain appearance, approximate. Spiral variants use the same transverse surface approximation; spiral sweep and meshing performance are not guaranteed. Keyway variants are rejected with an explanation because their dimensions are absent.
