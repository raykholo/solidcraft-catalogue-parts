# Camcar metric socket screws

`camcar.socket.screws-metric` covers metric socket-head cap screws (M1.6–M24),
button-head screws (M3–M12), flat countersunk screws (M3–M10), and cup-point set
screws (M3–M20), Types I and III. Both hex and dimensioned TORX PLUS drive
options are represented. All dimensions come from STANLEY Engineered Fastening
(Camcar), *Camcar Socket Screws Technical Manual*, Rev 2024, source S9100.
Printed page N equals PDF page N throughout the metric section (pp.43–59).
No vendor CAD, logo, photograph or third-party dimension was used.

The single generator keeps the thread table, parser, appearance exceptions and
checks common across these families. Its parametric form uses configuration
rows and suppressed alternatives; no user-entered free length can create a
nonstandard configuration. The code is ready for catalogue and geometry review;
SolidCraft results are pending, so it has no Checked guarantee yet.

## Codes

Local compact aliases use millimetres:

- `CC-socket-head-M6x20-HEX`
- `CC-button-head-M4x12-TORXPLUS`
- `CC-flat-head-M5x16-HEX`
- `CC-set-M6x8-HEX-I`
- `CC-set-M6x12-TORXPLUS-III`

Case is ignored; numeric spellings are canonical decimals without leading zeros
or redundant trailing `.0`. A cup point type is mandatory for set screws and
forbidden for the headed families. Other suffixes are rejected with a message.
These aliases are our catalogue selectors, not manufacturer ordering numbers.

The descriptive form accepts, for example, `M6 x 20 Hex Socket Head Cap Screw`
and `M6 x 8 Hex Socket Set Screw, Cup Point Type I`. This applies the manual's
nominal-size, length, drive and product-name sequence (p.16 note 15) to the
metric dimensions; the manual's actual `#6 x 0.75 TORX PLUS Drive Socket Head
Cap Screw, Alloy Steel Zinc Plated` example is inch and is deliberately refused
here. Material/plating suffixes are not accepted as dimensioned metric options.
The descriptive aliases are also resolved by the parametric form.

## Dimensions and length rules

| Data | Printed source | Model and check |
|---|---|---|
| `threads.csv` | p.45 Table M-2 | Coarse size/pitch selection; cosmetic designation; measured major cylinder within limits |
| `socket-head.csv` | p.46 Table M-4 | Body, cylindrical head, hex J/T or reference recess A/I |
| `fillets.csv` | p.47 Table M-5 | Minimum socket-head underhead radius, subject to transition envelope |
| `button-head.csv` | p.51 Table M-11 | Head envelope, side height, hex or reference recess, diameter-specific maximum length |
| `flat-head.csv` | p.53 Table M-13 | Theoretical sharp head envelope, body, hex or reference recess |
| `body-grip.csv` | p.48 M-6; p.54 M-14 | Major/body transition measured from the length datum; LB minimum and LG maximum |
| `thread-lengths.csv` | p.49 M-8; p.55 M-15 | Reference LT/LTT beyond the last tabulated body/grip length |
| `set.csv` | p.57 M-18; p.58 M-19 | Length-dependent hex engagement, reference recess, cup-point diameter |
| `lengths.csv` | pp.47,52,54,58 length notes | Only explicitly listed standard lengths |
| `appearance.csv` | Corresponding drawings/notes | Approximate illustration choices, never dimension checked |

Socket and button length is measured under the head; flat and set length is
measured overall. The external thread cylinder uses Table M-2's major maximum;
the unthreaded body uses the nominal body diameter. Full-thread headed screws
leave one pitch under the head, within the two-pitch allowance. The thread is
cosmetic: its profile, root and tolerances are not physical helical geometry.

Body/grip lengths between tabulated entries use the next shorter entry, as the
notes specify. Beyond the table, LT/LTT reference values govern. Button lengths
must satisfy both the p.52 standard-length list and Table M-11 column L. The
manual's p.3 warning applies: dimensional standards do not establish stock
availability. Sizes absent from a family's dimension table are refused even
when they occur in a mechanical/reference table elsewhere in the section.

Metric set screws are cup points only: p.58 note 13 calls other point styles
specials. Types I and III share the printed point-diameter limits; their
undimensioned floor/rim details are explicitly approximate. Hex engagement is
selected by length, with the final T applying to longer screws (p.57 note 1).
TORX PLUS I is a reference for longer lengths; shorter drives use an approximate
capped depth under note 2's “as deep as practicable” provision. That depth is
not dimension checked.

## Catalogue conflicts and deliberate refusals

- Table M-13 repeats M3; the identical duplicate is stored once.
- Flat-head drawing labels 90–92 degrees; notes 2 and 4 instead describe an
  82-degree seat. The model follows the drawing at 90 degrees and its printed
  sharp diameter/reference height. An 82-degree mating-seat fit is not claimed.
- The supplied M-6 text at length 70 gives M8 LG/LB as 36/37 and M10 as
  30.7/33. Those inconsistent rows are preserved. Configurations selecting them,
  including length 75 through the next-shorter rule, are refused pending visual
  review rather than repaired from a different standard.
- M20 Table M-18 prints `6IP` without recess diameter or engagement; M-20 prints
  `60IP`. The model does not choose between them; M20 TORX PLUS is refused.
- M20 length 12 has no extracted hex T. It is refused pending drawing review.
- M1.6 socket-head has no TORX PLUS recess dimensions and is hex-only.
- Standard flat lengths shorter than the reference head plus thread allowance
  cannot produce the nominal envelope and are refused.

## Checks and generated files

`codes.txt` covers every family, diameter, drive, cup style, standard-length
boundary and refusal class. The parametric harness additionally sweeps every
accepted configuration and descriptive aliases. `src/check.py` independently
measures the envelope, head datum, body and major diameters, hex across flats,
engagement floor, body/grip transition, cosmetic designation/extent and metadata.
Manufacturing limits that do not describe physical model features (flushness,
wall minima, fillet tolerances and thread minor/pitch limits) remain source
metadata; they are not represented as manufactured-fit certification.

`parametric/build.py` generates the model, table copies, derived configurations,
aliases and row provenance. `tools/provenance` regenerates PROVENANCE.md.
`runtime/package_export/camcar_socket_screws_metric.py` describes the v1 export;
its offline contract is included in `tools/test-parametric-runtime`. Package and
index publication retain the shared Checked gate and will refuse until actual
SolidCraft checks exist. No result or guarantee is fabricated to bypass it.

## Not guaranteed

- Button crown shape and its flat top (appearance, approximate).
- TORX PLUS lobe contour (appearance, approximate); the catalogue supplies
  recess span/reference engagement, not the complete lobe boundary.
- Cup interior floor and exterior lip bevel (appearance, approximate).
- Point/face bevel depths, edge breaks and flat-head fillet (appearance, approximate).
- Short TORX PLUS set-screw drive depth (appearance, approximate).
- Physical thread root/flanks, runout, coatings, manufacturing fit, strength,
  hardness, seating torque, surface finish and stock availability.
- An 82-degree flat-head mating seat; the drawing and prose conflict.

The external thread support remains cylindrical from the point datum through
the complete specified thread extent. Exterior point and cup-rim bevels
(appearance, approximate) are omitted because they shorten the cylindrical face
and clip the cosmetic thread on supported hosts. The cup interior remains an
approximation using the published point diameter. Catalogue references are
S9100 p.45 Table M-2 (thread limits), pp.47, 52 and 55 (point notes), and
pp.57–58 (set-screw point notes and drawing).
