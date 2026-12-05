# SPIROL coiled spring pins

Catalogue envelopes for standard, heavy and light duties, inch and metric, plus
the dimensioned 316 stainless family. The only source is SPIROL's US Coiled Spring
Pins Design Guide, 05/26. Printed page n corresponds to PDF page n+2.

`data/sizes.csv` contains all 89 diameter rows on pp.14–20, with dimensions in
printed units. `data/lengths.csv` contains every shaded diameter/length cell
(1,471), including cells without a stock asterisk. Light blue permits stainless
only; medium blue permits high carbon and stainless steels; dark blue permits
alloy steel only. White cells are rejected. Asterisks indicate stock, not the
boundary of the standard range. Values come from the published tables, not CAD.

The catalogue's code is `CLDP <diameter> x <length> <duty><material><finish>`;
`CLDP8X32MBK` is its p.13 example without spaces. Codes in `codes.txt` are compact
because the repository reserves whitespace for generator options. The parser
also accepts spaces and lowercase. Duty is M/H/L; material is B/C/D/W; K/T are
standard finishes. R/P/F are the p.12 available-to-order finishes. Phosphate R is
for carbon steel, P and F require stainless. Zinc T is refused at nominal
diameters at or above 8 mm or .312 inch (p.13). Inch and metric nominal diameters
do not overlap in these tables, so table membership determines units; lengths
use that diameter table's units. The printed decimal inch values are used
without substituting their rounded fractional equivalents.

The 316 family on p.20 has dimensions but no manufacturer ordering identifier.
`SPIROL316:2X8` is an explicit **library selection**, not a SPIROL order number.
`select_special(diameter, length)` exposes the same selection in Python; the
parametric form includes every special configuration and printed length. These
selections are also listed in `codes.txt` so they receive the same spec checks.
Series 500 and 600 on p.20 have descriptions but no dimension tables or ordering
identifiers; they cannot be generated from this guide.

The body is a solid envelope before installation, at D maximum and nominal L.
The straight conical ends use B maximum and C reference. The curved swaged blend
(appearance, approximate) is replaced by straight generators. Coil wraps and
bore (appearance, approximate) are omitted because neither their thickness nor
their inner diameter is dimensioned. Mechanical properties, tolerances,
straightness, plating and installed deformation are not simulated.

The spec check measures L, D, B and C, plus the derived envelope volume. Nominal
diameter, D minimum and recommended hole limits are checked as cited document
metadata outputs, in millimetres. `hole_min` and `hole_max` describe the host
hole, not a pin bore. Every drawn dimension and data output carries its source
page. Checks distinguish measured geometry from metadata; they do not claim to
verify the omitted coils or manufacturing tolerances.

`codes.txt` exercises every shaded cell plus every offered material/finish at
each diameter and explicit refusals. The parametric harness compares both forms,
checks data output and code round trips, switches every family through saved
configurations and back, and tests an invalid length edit. CI must establish
Checked status and generate previews; no results are claimed in this draft.
