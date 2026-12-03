# MISUMI Economy sprockets

Japanese nominal 25, 35, 40 and 80, and European 06B, 08B, 10B, 16B and
20B. Every tooth count and bore option in the supplied tables is listed in
codes.txt. The only published hub option is B. Chains and other nominal
sizes are rejected with a message.

Ordering: `C-SPA25B17-S-9` or `C-SPB06B10-N-12`. S is the plain H8 bore;
N is the keyed H7 bore with two radial taps 120 degrees apart. `10K`
selects a 10 mm bore with a 4 mm keyway where listed. Bore-dependent hub
sizes are preserved as separate rows, including the 06B, 08B and 10B tables.

The sources are MISUMI FA Economy series Products Catalog 2025, Thailand
HTML pages 740–748, printed 08-007–08-015. sources.toml includes each HTML
and page-image URL. Drawings were read directly from the supplied catalogue;
no vendor geometry, images, logos or other geometry library was used.
Overview pages 738–739 and chain attachment page 749 add no sprocket rows.

## Geometry and checks

For pitch p, tooth count T and roller diameter d, pitch-circle radius is
`Rp = p / (2 sin(pi/T))` and root diameter is `2 Rp - d`. Roller-seat
centres are spaced at `2 pi/T`; neighbouring centres are exactly p apart.
Each seat has radius d/2, taken from the adjoining catalogue chain drawing.
The plate uses printed Do and thickness, and its hub uses H and L. Small
Japanese sprockets retain their printed GD relief and its axial dimension.
The relief_width column records the hub-side neck width: 4.4* for No.35
and 5.2* for No.40. Its axial end is tooth thickness plus relief_width.
No.80 prints 10.4* without a GD diameter in its table; no relief is inferred.
On rows without relief the column merely splits a uniform hub
into two equal-diameter cylinders; it introduces no physical step.

The tooth seat opens to the rim along tangent sides. The catalogue does not
dimension flank blending or tip chamfers: this continuation is named
`(appearance, approximate)`, and no flank dimension is checked. This is
pitch/roller geometry, not a claim of certified chain engagement or load capacity.

check.py measures every codes.txt row: closed body, L, bore, H, Do, GD,
plate thickness, relief end where printed, roller-seat radius and count,
Dp with its printed rounding, pitch, derived root geometry, keyway width/depth
and thread designations where printed, tap angular separation, ell where
printed, and component/document part numbers. S has no keyway or taps.
Every retained machining-table row is exercised by an N ordering code.

Not guaranteed: unspecified tooth flank/tip details, edge breaks, surface
finish, screw solids and tap depth, H7/H8 manufacturing tolerances, tap axial
position where ell is omitted, and machining sizes absent from the catalogue's
keyway table. Those omitted sizes use explicit data/appearance.csv defaults;
checks do not certify them. The numerical defaults are illustration choices,
not interpolated standard dimensions. No vendor CAD comparison is performed.

## Parametric form and export

parametric/ builds one model driven by named dimensions, with configuration
rows for all catalogue combinations and rules suppressing unused tooth slots,
keyways and thread alternatives. The resolver uses the same cited CSV rows;
ci.sh compares the Python and inserted parametric parts through the unchanged
faithfulness verdict. The built .sc and real results are produced in CI.

runtime/package_export/misumi_sprocket_sprocket.py supplies the separate
solidcraft-generator/1 data-only export. The runtime tests validate its schema,
compare its commands with every Python code, exercise refusals and verify
parametric table parity. The exporter and index retain their Checked gate:
they cannot publish this generator until genuine SolidCraft results exist.
See LANE-TESTS.md for submitted checks and the remaining result requirements.
