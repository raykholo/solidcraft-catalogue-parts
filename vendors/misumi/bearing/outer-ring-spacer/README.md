# MISUMI Economy bearing accessories

All 34 outer-ring spacer size codes in all eight material/finish variants. A suffix selects a different bore at the same outer diameter. L is selected in 0.1 mm increments within each row's range; examples and row endpoints are exercised in codes.txt. Inner-ring spacers are outside this family.

Only the supplied MISUMI FA Economy series Products Catalog 2025 Thailand pages were used. sources.toml links each original HTML page and its page image and gives the printed page number. All published dimensions are rows in data/sizes.csv; illustration choices are rows in data/appearance.csv. No manufacturer CAD, photo or logo is included.

## Ordering and checks

The manifest declares catalogue grammar, inputs, examples and negative examples. Unsupported sizes, options and length combinations raise a message. codes.txt exercises every table row, including material variants and explicit rejections. src/check.py measures the resulting bodies with SolidCraft, checks closed solids, catalogue dimensions and cosmetic threads, and verifies part-number/material/tolerance metadata. Reference mating-shaft/bearing dimensions and service ratings are not geometry claims.

## Parametric package

parametric/pkgfiles.py exports tables and per-row provenance into the native solidcraft-generator/2 package. parametric/build.py builds its configured design, and parametric/ci.sh runs the independent shared insertion/spec-check harness. Discrete nuts/screws retain their construction as configuration alternatives; the spacer has one ring driven by D, d and a live L. Its resolver validates 0.1 mm increments, and the model bounds L by the selected catalogue row. Ordinary direct edits are continuous; catalogue increments are enforced when ordering a part.

## Not guaranteed

- Nominal geometry does not simulate manufacturing tolerances. Unspecified edge treatment and the nominal cosmetic-thread pilot are appearance, approximate.
- Chamfering is called out without a size; no chamfer is drawn. Reference Dh and applicable-bearing references describe the mating bearing and do not add geometry.

## Validation status

Draft awaiting SolidCraft checks, rendered preview and parametric faithfulness. No Checked badge or identical verdict is claimed. Publication into the catalogue index and the legacy checked-package exporter is subject to the existing check-result gates; these are not bypassed for a draft.
