# MISUMI Economy idlers

The generator covers the supplied Thailand FA Economy series Products Catalog
2025 idler pages 672–693 (printed 07-033–07-054): S2M, S3M, S5M, S8M, S14M,
MXL, XL, L, H, T5, T10, AT5, AT10, and flanged and unflanged backside belt
tensioners. Each expanded ordering selection is a row of `data/sizes.csv`.
Material restrictions, starred sizes, belt widths, shaft bores and bearing
layouts are encoded by the presence of exact rows. Unsupported selections and
accessory options produce a rejection message. No vendor CAD, photos or logos
were used. `sources.toml` links both the HTML and page images and records the
printed page numbers.

Python builds a pulley with E-diameter ends, an OD tooth land, flanges, bearing
seats and one or two bearing annuli. The physical nominal dimensions W, F, OD,
E, A, d, D, B, S and Dh are checked for every applicable code. PD is a reference
circle rather than a physical face. The check deliberately does not infer
physical geometry from PD, including where the table is inconsistent.

Tooth grooves are circular cuts at the printed tooth count. Their diameter is
an explicit appearance choice in `data/appearance.csv`; they do not reproduce
a standardized belt-engagement profile. The flange section is a square-step
approximation, with its outer lip occupying half the available end width.
The bearings use the printed envelope dimensions; seals, rolling elements and
retaining rings are omitted. Flat idlers have no printed bearing outer diameter,
so that diameter and the unlabelled internal clearance are approximate. These
features are named `(appearance, approximate)` and listed in `generator.toml`.
No groove shape, bearing detail or other appearance dimension is certified.

`codes.txt` lists every row and explicit refusals. The declaration patterns
route catalogue-shaped codes; the parser validates exact combinations. Centre
codes accept the optional separator before the belt used in some examples.
The parametric form uses one feature graph with configuration parameters and
suppression rules for tooth count, flanges and the second bearing. It retains
all source citations and has a shared faithfulness harness including switches
between toothed, flat, flanged and bearing layouts. See `parametric/README.md`.

## Catalogue discrepancies

- The backside example prints E-AFDB9-20W, while the type table consistently
  specifies E-AFBD. The transposed example is rejected.
- The S2M 30-tooth side-bearing PD cell reads 19.01; it is retained literally.
- The final AT10 side-bearing row prints 22 teeth with PD 82.75, OD 80.9 and
  belt AT10150 but A 26.5/W 32.5. These values are retained without correction.
- Some AT10 side-bearing bearing designations print x1 despite the two-side
  section drawing. The designation is retained in the table; the two-side
  layout places one bearing at each end using the printed d, D and B.
- The XL 36-tooth side-bearing XL050 row prints shaft bore 10 with a 6001ZZ
  bearing designation. The model retains d=10 instead of inferring a different
  bore from the bearing's designation.

No Checked or Reviewed guarantee is claimed until real SolidCraft checks and
independent review are available. The package exporter and catalogue index
intentionally refuse generators below Checked; those gates are unchanged.
