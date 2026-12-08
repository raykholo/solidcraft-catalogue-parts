# 80/20 T-slot extrusions

Draft generator `8020.tslot.extrusion`, version 0.1.0. Not made, endorsed or checked by 80/20.

Profiles: 1010, 1020, 1030, 2020 and 2040 (10 series); 1515, 1530,
1545 and 3030 (15 series). There is no 1040 option.

## Ordering codes

`<profile>-<length in inches>`, for example `1010-48` or `1515-36.5`.
The supplied part-number-naming images explain only the four-digit profile code;
the hyphen and decimal cut length are this generator's convention. None shows a
finish suffix, so suffixes including `-BLACK` are refused. The supplied pages
specify clear anodize. Maximum length is 242 inches on every product page;
minimum length is not published and is assumed to be 0.5 inch.

## Sources and model

Only the manufacturer's supplied product pages and dimensioned end views were
consulted (fetched 2026-12-05). Inch values remain in `data/`; native geometry
converts them to mm. `sources.toml` cites each profile page separately.
`Surface Area` is interpreted as cross-section area, as directed for this series.
No vendor CAD, images, text excerpts or logos are included.

| Profile | Product page |
|---|---|
| 1010 | https://8020.net/1010.html |
| 1020 | https://8020.net/1020.html |
| 1030 | https://8020.net/1030.html |
| 2020 | https://8020.net/2020.html |
| 2040 | https://8020.net/2040.html |
| 1515 | https://8020.net/1515.html |
| 1530 | https://8020.net/1530.html |
| 1545 | https://8020.net/1545.html |
| 3030 | https://8020.net/3030.html |

The outline-by-sides builder follows the MISUMI extrusion builder's approach.
Slots, closed cavities and bore circles form one section extruded along X.
The parametric form uses nine alternative sections and a free cut length.
Package rows remain `needs_review` until release checks and independent review.

## Checks and current limitations

Acceptance follows the dimensioned drawing: each outline and void has mean
contour distance at most 3 mil and p95 at most 10 mil. Sharp undercut tips may
use a radius at most .010 inch; this model uses .005 or .009 inch. Distances below are
raster measurements at the fitted scale and centre, not native dimension probes.
The raster has finite resolution and includes dimension leaders.

The fifth pass restores the pass-3 cavity starting values for 1030, 2020 and
2040, refines their contours, and gives the 2040 separator cavities independent
rounds, flats and reach. The outline includes the short return wall between each
roof tip and its unchanged 45 degree flank. Tip positions and unprinted rounds
are fitted to raster contours (appearance, approximate) in data/measured.csv; printed table dimensions are unchanged.

Section properties are computed from the drawn section; 80/20's published values
come from the production die. They are reported, never optimization targets.
The checker retains sanity bands of 5% for area and 8% for IX/IY.

The seventh pass uses the printed slot span and wall-end dimensions directly.
The outer diagonal webs retain the printed lip thickness, while the central
cavity flanks use the separately printed web dimension (.186 on 3030).
The 3030 cavity tip uses a .040 inch approximate round to fit the shorter
return between the corrected flanks without overlapping tangent runs; the
raster-fitted tip reach is retained. Native face probes cover span, wall end, corner webs and central cavity webs.
The deliberate failing assertion has been removed; actual measurements decide
acceptance. Package rows remain needs_review until release checks pass.

The contour fit gate remains mean <= 3 mil and p95 <= 10 mil per contour.
Seventh-pass offline fitting passes eight profiles. The 2040 outline has
p95 10.3 mil against the unchanged 10 mil limit (mean 1.6 mil). It is not
accepted; release checks and fit resolution are pending. The raster metric
uses Manhattan pixel distances. Undercut radius refinements from .005 to .009
inch on 1030, 2020 and 2040 move those rounds by at most 1.66 mil. Section properties remain sanity checks,
with 5% area and 8% inertia bands, never optimization targets.

## Not guaranteed

- Minimum cut length and cut-length code notation (assumed conventions).
- Align-a-grooves measured from raster end views; groove transitions require review. Drop-lock surface detail omitted (appearance, approximate).
- Clear anodize colour (appearance, approximate).
- Unprinted radii and void flats fitted to raster drawing contours
  (appearance, approximate; about 0.01 inch raster precision, not printed dimensions).

The offline draft is not a substitute for the manufacturer's specifications.

Not made, endorsed or checked by 80/20. Each profile links to its 80/20 product page (https://8020.net/<profile>.html).

## Section properties

Computed from the drawn section and compared with 80/20's published values. The published values come from the
production die, which the drawings do not fully dimension, so they are reported here, not matched. The checker keeps
sanity bands of 5% for area and 8% for IX/IY.

| Profile | Area (in²) computed / published | IX (in⁴) computed / published | IY (in⁴) computed / published |
|---|---:|---:|---:|
| 1010 | 0.4434 / 0.437 (+1.5%) | 0.0455 / 0.0442 (+2.9%) | 0.0455 / 0.0442 (+2.9%) |
| 1020 | 0.7920 / 0.787 (+0.6%) | 0.3122 / 0.3078 (+1.4%) | 0.0846 / 0.0833 (+1.6%) |
| 1030 | 1.1530 / 1.14 (+1.1%) | 0.9786 / 0.9711 (+0.8%) | 0.1245 / 0.1238 (+0.6%) |
| 2020 | 1.2390 / 1.228 (+0.9%) | 0.5607 / 0.5509 (+1.8%) | 0.5607 / 0.5509 (+1.8%) |
| 2040 | 2.3010 / 2.29 (+0.5%) | 3.6128 / 3.5168 (+2.7%) | 1.0659 / 1.0513 (+1.4%) |
| 1515 | 1.1641 / 1.152 (+1.1%) | 0.2593 / 0.2542 (+2.0%) | 0.2593 / 0.2542 (+2.0%) |
| 1530 | 2.0921 / 2.077 (+0.7%) | 1.8258 / 1.8042 (+1.2%) | 0.4890 / 0.4824 (+1.4%) |
| 1545 | 3.0684 / 3.002 (+2.2%) | 5.7777 / 5.6929 (+1.5%) | 0.7256 / 0.7097 (+2.2%) |
| 3030 | 3.3545 / 3.212 (+4.4%) | 3.3647 / 3.4133 (-1.4%) | 3.3647 / 3.4133 (-1.4%) |
