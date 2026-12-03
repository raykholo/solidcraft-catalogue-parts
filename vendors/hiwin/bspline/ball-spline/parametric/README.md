# Parametric linear ball spline

One model, 120 configurations (five sizes, two nut forms, four nut counts, three
accuracy grades). All dimensional parameters come from ../data/nuts.csv; build.py
copies the same table for the Rhai resolver. Accuracy changes ordering metadata.
Shaft length and straight-groove length are free ordering parameters. The latter
constrains nut fit but does not assert an undocumented track shape.

Run `python3 build.py --package-only` to refresh tables and the manifest without
SolidCraft. `ci.sh OUT` builds the model and performs parser parity, geometry,
spec checks, saved-model row switches and the unchanged parametric verdict.
All 120 rows are swept in addition to codes.txt.

The Python and parametric builders use the same geometric operations, with
numeric dimensions in Python and named parameter expressions in the model.
Alternate RS/FS feature groups and unused nuts are suppressed per configuration.
A configured working copy supplies free lengths before insertion, so the harness
does not silently rely on unsupported insert_design parameter overrides.

No geometry comparison result is claimed yet. Tests run after the draft is
submitted. Ball tracks and other undocumented details remain appearance,
approximate as documented in ../generator.toml and ../README.md.
