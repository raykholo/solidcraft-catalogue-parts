# Camcar torx-plus-key

Source: manufacturer's Camcar Socket Screws Technical Manual, Rev 2024,
printed pages [40, 62], dimensional tables cited in sources.toml. Adjacent applicability
and strength tables do not supply additional geometry.

Codes: `TP-I-SIZE-S`, `TP-M-SIZE-L`, or `TP-M-SIZE-B`.
I means inch, M means metric; fraction separators become underscores (1/8 -> 1_8).
S and L select short and long series; B is a straight bit with an illustrative
25 mm length (appearance, approximate). These compact codes are local designations.
Every supported table row and series is listed in codes.txt. Missing series are refused.

Hex dimensions use midpoints of the printed limits and the published minimum bend
radius. Original limits remain in sizes.csv, including apparent transcription or
publication anomalies (9/64 width, 1 inch corners, metric 6 mm corners and 12 mm
long-series reversed limits). The reversed 12 mm long series is refused pending
clarification. Metric 14, 17 and 19 mm have no long-arm length and support bits only.
No number is silently corrected from another source.

TORX PLUS is the catalogue drive name. Its cross-section is an illustrative six-lobe
polygon (appearance, approximate), not a gauging profile. A and B bound its radial
extent, but the table does not specify the complete curve. No bend radius is given:
these keys have a sharp bend (appearance, approximate). All chamfers, corner
truncations, coatings, markings and bit lengths are not guaranteed. No strength,
hardness, fit or tolerance certification is claimed. See generator.toml.

Parametric form: parametric/build.py creates a configuration-driven native model;
parametric package tables are copied from data. Geometry verification awaits CI.
