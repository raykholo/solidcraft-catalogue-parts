# MISUMI Economy rotary shafts

Catalogue: MISUMI Thailand FA Economy series Products Catalog 2025, HTML pages
624–639, printed 06-037–06-052. Source S40 cites the manufacturer HTML pages
and their mobile page images. No vendor CAD, logos or photographs are included.
The SVG icon is an original schematic.

The CSVs cover the published combinations of straight, one/both ends tapped,
both ends stepped, double stepped, retaining-ring-groove and keyed/grooved
shafts. They include h8/g7, material/finish choices, wrench-flat base types,
with/without retaining-ring accessories and outside-datum groove types.
Unavailable diameter/type combinations have no family row and are refused.

`codes.txt` exercises every family table row, the printed ordering examples,
alterations and explicit refusals. Every dimension comes from `data/*.csv`;
ordering ranges, tap selections and alteration availability are table-driven.
`src/check.py` measures section diameters and end positions, groove roots and
walls, slot floors and widths, thread extents, specified chamfers and metadata.
All results remain unverified until the worker or CI runs these checks.

On stepped shafts, L is the main section. F/T extend beyond its shoulders.
Double-step F/T include H/Z, as drawn on HTML 634. Groove B/S and F/S specify
the inner groove edges; the outside-datum P spans the outer groove edges.
The second WKC position is WKC+C+K. SFC adds a reference and angled flat;
KFC on double-stepped shafts adds the angled flat only.

Ordering alterations include the offered KC/WKC/KZ, PKC/QKC, FC/WFC,
SFC/KFC, SC/KWC, UC, TA/TB/TL/TR/TF/TT, LKC, MD, CD and PM/QM forms.
The resolver rejects missing or duplicate arguments, unavailable options,
invalid increments, out-of-range features and insufficient machining clearance.
M2.6 is explicitly refused because the catalogue gives no pitch and the host
has no coarse designation for it. Step alterations requiring a groove/keyway
on a diameter with no published detail row are explicitly refused.

The parametric directory supplies a reusable native model builder, independent
Rhai resolver, inverse mapping, parity/insertion/spec-check harness, package
export and CI entry point. `tools/test-parametric-runtime` includes catalogue
coverage and model contracts. CI must produce the built model and verdict;
this change does not claim an identical or Checked result without them.

Not guaranteed (appearance, approximate): unspecified end chamfers are omitted;
keyway ends are rectangular instead of assigning an unprinted cutter radius;
included retaining rings are omitted; WFC's second flat is rotated 90 degrees
because its angle is not specified; surface colours and tolerance envelopes
are not modelled. These appearance choices are not dimension-checked.

Open catalogue questions: HTML 638 prints a positive +0.004 upper g7 limit
for D6, unlike the other g7 tables; that printed value is retained as metadata.
HTML 629's both-ended deep-tap inequality is unclear; MD is implemented only
for the one-ended family where it is actually offered on the ordering page.
Accessory shaft codes include the shaft geometry but no retaining ring bodies.

Provenance is generated with tools/provenance. Publication and generator/1
exports retain the repository's Checked gate. A missing preview and absent
SolidCraft check results are pending CI artifacts, never fabricated evidence.
