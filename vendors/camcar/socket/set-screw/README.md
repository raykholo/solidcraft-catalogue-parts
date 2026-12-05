# Camcar inch set-screw

Vendor: STANLEY Engineered Fastening (Camcar), plain text only.

Source: Camcar Socket Screws Technical Manual, Rev 2024. PDF page numbers equal printed
page numbers for pages 12 and 32–37. See sources.toml; each CSV row records source and page.

Compact grammar: `SS:SIZE:UNC|UNF:POINT:hex|TORX PLUS:LENGTH`.
Point choices: cup, flat, cone, oval, half-dog, external-knurled-cup, internal-knurled-cup.
Example: `SS:1/4:UNC:cup:hex:0.75`.
Text designation: `1/4 x 0.75 UNC Hex Socket Set Screw, Cup Point`.
An optional TPI after the size is validated against Table I-1; numbered sizes accept #.
Lengths accept fractions, mixed fractions and two-place nominal decimals. Page 33 note 4
requires nominal length as a two-place decimal; its rounded increments .030/.060/.130
are interpreted as the corresponding 1/32, 1/16 and 1/8 fractional series. Above one inch,
steps are 1/4 through two inches, 1/2 through six, and whole inches above six, without
an arbitrary upper limit. Fractional lengths are rounded once, half-up, to nominal decimals.
Other decimals are rejected rather than silently snapped to a standard length.
7/16 screws are refused: the rendered printed Table I-24 itself gives 0.4370 in its
first half and 0.4375 in the continued half. No correction is inferred.

The body and points are revolved profiles; the oval point is a spherical arc; half-dog
uses P and Q; flat/cup use C; cone angle changes at Y. Hex sockets are six planar walls.
Catalogue class 3A UNRC/UNRF threads use host UNC/UNF cosmetic designations, with sizes
and TPI exclusively from Table I-1. Availability is not implied by dimensional tables
(manual page 3). TORX PLUS is used only as the catalogue drive name.

## Not guaranteed

- TORX PLUS flank profile is appearance, approximate; only the reference recess diameter and applicable minimum engagement are published.
- Knurl count, depth and flank shape are appearance, approximate.
- Cup cavity depth, socket-end chamfer extent and short-screw socket engagement are appearance, approximate; short-screw engagement is not dimension-checked.
- Threads are cosmetic; physical thread flanks, root rounding, hardness, finish and manufacturing tolerances are not simulated.

## Validation

SolidCraft geometry, previews, per-row spec checks, Rhai and parametric faithfulness remain
for CI. No passing result is claimed. Run parametric/ci.sh with an output under .lane/.

The whitespace-delimited `codes.txt` uses compact codes only; `TORX-PLUS` is the
compact spelling of the TORX PLUS drive (Table I-24, pages 32–33). Catalogue
text designations remain accepted by the Python parser directly. Pin designations
follow page 37 note 6; spaces belong to the designation, not build options.
