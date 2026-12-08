# MISUMI Economy electric gripper

Catalogue-only reconstruction of every model in the cited Thailand 2025 family pages. All published protocol/model combinations and cable lengths L1/L3/L5 appear in codes.txt. Unsupported combinations and unknown build options are rejected with messages.

X is catalogue length, Y is width, and Z increases from the tool mounting face (zero) towards the cable end (H). Coordinates in the interface CSV are datum conversions of the drawing ordinates. Each row cites the manufacturer page; no vendor CAD or other sources were used.

The housing, supplied jaw blocks and rotary carrier are separate native bodies. Accessory fingers and suction cups are excluded, as in the catalogue. The default is the drawn pose. For jaw families, build option `open` moves each jaw outwards by half the printed total stroke; this is a presentation option, not part of the ordering code. Parametric parameter `opening` selects zero or one for the same two poses. The rotary carrier stays at the drawing angle.

Checks inspect the housing envelope, tool faces, rotary carrier dimensions where printed, and every tabulated thread/dowel/port axis and depth. Open fixtures check the displaced interface axes against the total travel. Appearance outlines, slot length/end form, jaw engagement depth and undimensioned carrier surfaces are not dimension-checked. See generator.toml for the complete not-guaranteed list.

The parametric form and data-only package exporter use these same tables. Native geometry, previews and equivalence await SolidCraft CI; no successful results are claimed.
