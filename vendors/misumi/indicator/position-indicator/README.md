# MISUMI Economy position indicators

Standard (N), front (M) and vertical (T) displays, both rotation directions,
spindle pitches 1–5, steel nominal 14 mm bore and stainless bores 6/8/10/12/14 mm.
The CSE6/8/10/12 reducing sleeves are included with their cross holes and printed
chamfers. Examples: `E-DPNR3`, `E-DPTR3-CSE10`, `E-DSTR3-10`.

Only manufacturer catalogue pages 383–385 were used. Page 384 is printed 03-087;
page 385 repeats the printed 03-088 label. Dimensions and options live in the
cited CSV tables. The shaft axis is Z; the housing back is Z=0 and the shaft
centre is X=Y=0. Locating pin offset is along +Y. All display variants use this
common mounting coordinate system.

The checker measures the envelope, shaft bore, collar, locating pin, set-screw
station and thread, optional sleeve bore/length/cross hole/chamfers, and metadata.
Every catalogue combination is represented in codes.txt, along with unsupported
option combinations and their rejection messages.

Not guaranteed: decorative housing contour, windows and colours (appearance,
approximate). The top slope, backboard contour, dust cover, cushion, screw body
and screw drive are omitted. Nominal F7/h7/h9 dimensions are modelled, not fit
clearances, tolerance extremes or physical rotation/display behavior. The sleeve
is positioned flush with the collar front as an assembly presentation; this
position is not a separate catalogue guarantee.

The native parametric form uses configuration rows and suppressed sleeve
features. Its independent Rhai resolver reads copies of the catalogue tables.
No geometry or equivalence result is claimed until validation runs; this draft
is not Checked and must not be published as a checked catalogue generator.

## CSE12 catalogue conflict

The indicator collar detail in S1, printed page 03-086 (catalogue page 383),
gives CSE12 a length of 17, an outside diameter of 14, a bore of 12, a C1.0 outer
nose chamfer and C0.2 bore chamfers. The radial wall is (14 - 12) / 2 = 1 mm,
but the two 45-degree chamfers at the front need 1.2 mm. Built as printed, the
two cones cross 0.1 mm behind the front and the sleeve is only 16.9 long.

Rule: the printed overall length governs. Where the bore chamfer plus the nose
chamfer exceed the radial wall, the nose chamfer is reduced to the wall minus the
bore chamfer. The length is the functional dimension; a chamfer is reduced to fit
the wall, as a machinist would. For CSE12 the nose is built as C0.8, the bore
chamfers stay C0.2, and the two front cones meet at the front face (z = 17),
leaving no flat annulus there. CSE6, CSE8 and CSE10 have enough wall and are
built as printed.

`effective_nose_chamfer` in `src/indicator.py` computes this for the direct
model, the checker and the parametric configuration cells. The data tables keep
the printed C1.0; the CSE12 nose check row keeps that name and notes the reduction.
