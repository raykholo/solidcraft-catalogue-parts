# Atlas Tube ASTM A500 rectangular HSS

Contains all 299 rows in `Atlas-HSS-Section-Properties-A500-Rectangles.pdf`. Each CSV row cites S1 and its PDF page (the tables have no printed page numbers). The exact catalogue call-out selects the row; unlisted sizes are refused with a message. All table columns are retained in imperial units, including nominal and design wall, weight, area, section properties and surface area. These properties are cited data outputs, not geometry checks.

Geometry uses outside H and B or OD and **design wall**, converted from inches to millimetres. Nominal wall remains data. Square and rectangular tubes use square corners (appearance, approximate). The Atlas comparison sheet (S2, PDF page 2) lists A500 corner radii under TOLERANCES; the A1085 flyer (S3, PDF page 2) states A500 `r < 3t`. These are limits, not a stated outside radius used for the section. A1085 radius ranges do not define an A500 radius. No modelling radius is inferred from a tolerance, area or section property. Round sections use concentric circles.

Length is a free user input, default 1000 mm, range 1–12000 mm; these are application limits, not catalogue dimensions. Python callers use `parse(code, length_mm=...)`; the parametric model exposes `length` for saved-model edits.

Checks measure outside dimensions (H and B or OD), actual design-wall distance, closed body and length. Square and rectangular A, I, S, r, Z, J and C are cited data outputs only; their square-corner geometry does not represent the published area or section properties. For round sections only, a row gets a measured volume/length area check if its printed OD and design wall give `pi * wall * (OD - wall)` within half the last printed digit of published A. Eligibility is determined from table inputs before measurement, never from a measured result. Other round A values remain data outputs. The rounding band is never widened. No density is stated in the sources, so weight is data only. No inertia or other section property is dimension-checked.

Not guaranteed: surface finish (appearance, approximate); physical corner shape; mass from density. Square corners are an explicit modelling limitation. No vendor CAD, logos or photos are included.

See `parametric/` for the parameter-driven model builder and comparison harness. SolidCraft checks, preview and parametric verdict are pending; no Checked status is claimed.
