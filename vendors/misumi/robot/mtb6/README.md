# MISUMI Economy E-MTB6

Belt-driven single axis robot, primary motor layout BM|BW. Every catalogue
stroke has a fixture in `codes.txt`; motor brand and sensor options are metadata.
Unsupported motor positions, custom motors, lead, power and stroke combinations
are rejected with a message. The external motor is purchased separately.

Dimensions come only from the supplied 2025 manufacturer catalogue: ordering
page 225 (printed 01-188) and drawing page 226 (printed 01-189).
`sources.toml` records both the manufacturer HTML and page-image URLs.
`dimensions.csv` holds printed dimensions; `strokes.csv` derives the stroke
length and mounting pattern from the labelled dimension chains. Appearance
estimates are separate in `appearance.csv` and are never dimension-checked.

The native design represents the actuator envelope and carriage top, with its
tapped mounting holes and the published base mounting array. The carriage is
fixed at the drawing origin; it is not an animated mechanism. Base, cover and
carriage are fused into a single envelope body. The motor-mount outline follows
the primary drawing's external length, with unlabelled subdivisions marked
`(appearance, approximate)`.

See `generator.toml` for the full Not guaranteed list, including locating and
accessory holes, slot details and internal geometry. Unlabelled table outline
or hole coordinates are explicitly approximate. No vendor CAD is consulted.

The parametric form builds one expression-driven native model with a
configuration for each cited stroke. It suppresses unused base-hole stations;
it does not regenerate a Python solid per configuration. CI must build the
model, check every code both ways, and run the unchanged parametric verdict.
No release checks, preview or equivalence results are claimed before CI.
