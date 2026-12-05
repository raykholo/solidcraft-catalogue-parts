# MISUMI Economy Tolerance-selectable both-ends-tapped pivot pins

Every size, material, treatment and ordering option in this family's table on catalogue HTML page 879, printed 10-016. Dimensions, ranges, increments and exclusions are expanded into data/configurations.csv. Each row has a source and printed page; sources.toml links both the manufacturer's HTML and drawing image.

The ordering code selects a table row; all remaining tokens are required in their catalogue form. Unsupported dimensions, steps, duplicate options and unknown tokens are rejected with a message. codes.txt covers every table row, selectable tap, tolerance and length boundary. Its negative cases exercise unsupported combinations.

L follows the drawing datum: retaining-ring inner edge, cotter-hole tangent, or shoulder to thread end. Cotter overall length uses the printed L1 offset. Set-screw flats require F and E; F=0 is allowed.

Nominal geometry includes labelled grooves, flats, socket recesses and thread designations. Reference relief values do not define a complete groove shape and are omitted (appearance, approximate). Supplied accessories, unspecified chamfers, pilot/drill points and finish appearance are omitted (appearance, approximate). No manufacturing tolerance or physical hardness is simulated.

The parametric form uses the same command recipe with named numeric parameters, per-size literal thread features and configuration rows. parametric/ci.sh builds the model and runs the unchanged faithfulness harness. There are no SolidCraft results yet; no Checked or identical status is claimed.
