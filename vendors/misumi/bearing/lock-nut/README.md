# MISUMI Economy bearing accessories

C-AN00–10 bare AN nuts, C-ANAW00–10 nut/washer sets, C-FM12–60 F nuts including the M20x1.5 code C-FM20-1, and E-ELN/E-ELNS10–50 eccentric nut pairs. R, compact and loosening-prevention types are outside this family.

Only the supplied MISUMI FA Economy series Products Catalog 2025 Thailand pages were used. sources.toml links each original HTML page and its page image and gives the printed page number. All published dimensions are rows in data/sizes.csv; illustration choices are rows in data/appearance.csv. No manufacturer CAD, photo or logo is included.

## Ordering and checks

The manifest declares catalogue grammar, inputs, examples and negative examples. Unsupported sizes, options and length combinations raise a message. codes.txt exercises every table row, including material variants and explicit rejections. src/check.py measures the resulting bodies with SolidCraft, checks closed solids, catalogue dimensions and cosmetic threads, and verifies part-number/material/tolerance metadata. Reference mating-shaft/bearing dimensions and service ratings are not geometry claims.

## Parametric package

parametric/pkgfiles.py exports tables and per-row provenance into the native solidcraft-generator/2 package. parametric/build.py builds its configured design, and parametric/ci.sh runs the independent shared insertion/spec-check harness. Discrete nuts/screws retain their construction as configuration alternatives; the spacer has one ring driven by D, d and a live L. Its resolver validates 0.1 mm increments, and the model bounds L by the selected catalogue row. Ordinary direct edits are continuous; catalogue increments are enforced when ordering a part.

## Not guaranteed

- Nominal geometry does not simulate manufacturing tolerances. Unspecified edge treatment and the nominal cosmetic-thread pilot are appearance, approximate.
- Eccentric nut offset a and the exact conical seating/contact contour are appearance, approximate; the neutral drawing is concentric, with separate lower and upper bodies at the printed minimum L. No locking-force or interference guarantee.
- ANAW washer outer-tab root outline, placement around the circumference and bend transitions are appearance, approximate. Washer mounting-groove reference dimensions describe the mating shaft, which is not modelled.
- F locking-hole entry radius and drilling depth, screw/pin solids and phosphor-bronze contact contours are appearance, approximate. Locking threads and their printed angles are retained.

## Validation status

Draft awaiting SolidCraft checks, rendered preview and parametric faithfulness. No Checked badge or identical verdict is claimed. Publication into the catalogue index and the legacy checked-package exporter is subject to the existing check-result gates; these are not bypassed for a draft.
