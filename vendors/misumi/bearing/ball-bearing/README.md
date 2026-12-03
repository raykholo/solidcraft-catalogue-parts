# MISUMI Economy radial ball bearings

Nominal purchased-part envelopes from the manufacturer's Thailand FA Economy
series Products Catalog 2025, printed pages 09-010 through 09-029 and 09-035.
Each size and option has its own cited row in `data/sizes.csv`. This includes
small and standard plain bearings, steel ZZ, DDU, open and ZZC3, stainless ZZ,
steel and stainless flanged ZZ, and standard / antistatic POM.

The shaft axis is Z, with faces at zero and B. Flanges occupy B-C through B.
Only exact available ordering codes are accepted. The five open steel codes
marked unavailable on printed 09-020 remain in the table and are refused.
Options are not freely combined across sizes or materials.

## Not guaranteed

The model is an envelope annulus. Balls, raceways, cage, shields and seals are
omitted (appearance, approximate). It is unsuitable for mass or interference
analysis inside the bearing. Chamfers, corner radii, tolerances and C3 internal
clearance are not modelled. Colour, marking and finish are appearance,
approximate. Load, speed, life and material performance are not checked.
POM values are explicitly reference only in the catalogue.

## Verification

Every accepted table row is in `codes.txt`; `src/check.py` checks d, D, B,
and flange D1, C through cylinder faces and the shoulder plane. The parametric
form uses the same envelope construction with named parameters and configuration
rows, and an independent Rhai resolver. CI must establish geometric faithfulness
and generate check results and previews before publication. No Checked or
Reviewed guarantee is claimed yet.
