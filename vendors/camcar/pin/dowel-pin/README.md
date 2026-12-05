# Camcar inch dowel-pin

Vendor: STANLEY Engineered Fastening (Camcar), plain text only.

Source: Camcar Socket Screws Technical Manual, Rev 2024. PDF page numbers equal printed
page numbers for pages 12 and 32–37. See sources.toml; each CSV row records source and page.

Compact grammar: `DP:standard|oversize:SIZE:LENGTH`, for example `DP:standard:1/4:1`.
The page 37 designation grammar is accepted, for example
`Pin, Hardened Ground Machine Dowel - Standard Series, 1/4" x 1", Steel`.
Fractional/decimal equivalents and optional `, Phosphate-Coated` are accepted.
The finish is descriptive only. Only page 36 preferred lengths are accepted.

Both diameter series use Table I-26 basic diameters. The pointed end uses the published
B maximum and 16-degree taper; the crown is a circular C-minimum radius. Short pins
follow note 2d to maintain at least 75 percent effective length.
The rendered printed page really labels one dimensional row 3/32 and the preferred-length
row 5/32. Both sizes are refused with a conflict message, rather than borrowing either row.
The page 37 example's 3/8 x 1-1/2 length is not preferred and its 0.6150 oversize diameter
has no Table I-26 row; example syntax does not authorize invented dimensions.

## Not guaranteed

- Crown is selected as a radius at the published minimum C; pointed-end edge breaks are omitted.
- The short-pin taper follows the effective-length exception in page 36 note 2d.
- Hardness, roughness, straightness, finish and manufacturing tolerances are not simulated.

## Validation

SolidCraft geometry, previews, per-row spec checks, Rhai and parametric faithfulness remain
for CI. No passing result is claimed. Run parametric/ci.sh with an output under .lane/.

The whitespace-delimited `codes.txt` uses compact codes only. Catalogue text
designations remain accepted by the Python parser directly, following page 37
note 6; spaces belong to the designation, not build options.
