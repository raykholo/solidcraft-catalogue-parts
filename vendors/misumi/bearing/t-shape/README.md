# MISUMI Economy t shape

Covers every size and material/type combination in the family's supplied
catalogue pages: HTML 833 (printed 09-060), HTML 834 (printed 09-061), HTML 835 (printed 09-062), HTML 836 (printed 09-063), HTML 837 (printed 09-064), HTML 852 (printed 09-079).
Each `data/parts.csv` row is a valid catalogue configuration, with source and
printed page. The configurable pilot series stores integer bounds rather than
expanding all length/position permutations. Missing pilot position defaults to
the printed minimum. Unsupported options and combinations are refused.

Bearings are annular envelopes. Z follows the shaft; flange parts start at
Z=0, and T profiles stand on Y=0. The tables derive flange position, seat
positions and mounting coordinates from the labelled drawing. The check
measures housing and bearing extents, bores, seats, bolt centres, counterbores,
pilot diameters, T-profile shoulders, key grooves and cover envelopes where
present. Every data row has a code in `codes.txt` (range endpoints for the
configurable family). NA changes delivery metadata only.

## Not guaranteed

- Bearing internals, rolling elements, shields, retaining rings and retaining-ring grooves are omitted; bearings are envelope solids only.
- Undimensioned edge breaks, surface finishes, dimensional tolerances, masses and load ratings are not simulated.
- Housing internal shoulders are simplified to cylindrical seats at the bearing envelopes and a nominal dh connecting bore; groove and cover screw details are omitted.
- Captured covers are simple annular envelopes: oil-seal and O-ring grooves, collars, spacers, seal lips and screws are omitted (appearance, approximate).
- Compact outlines use the H circle clipped to width W; square outlines use circle H clipped by square K. Lightweight reference profile dimensions are approximate catalogue reference values.
- Mounting tapped holes use the printed tap-drill diameter (nominal M on page 813); helical threads are omitted (appearance, approximate).
- KKC and KCC chamfer alterations and combinations of alterations are not modelled and are rejected explicitly. NA changes delivery metadata, not assembly placement.
- Captured long pilot reliefs on starred lengths are omitted (appearance, approximate); the nominal pilot envelope is retained.

## Validation

SolidCraft checks, preview and faithfulness results are pending. No Checked or
Reviewed claim is made. `parametric/ci.sh` builds the parametric design and
compares every fixture with the Python generator using the unchanged shared
verdict runtime. See the lane test record for offline validation status.
