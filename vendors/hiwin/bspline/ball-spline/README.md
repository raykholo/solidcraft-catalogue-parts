# HIWIN linear ball splines

RS cylindrical and FS flanged nuts with a solid shaft, in all five published
sizes: 13, 16, 20, 25 and 32. One to four nuts are supported. This draft awaits
SolidCraft specification checks and parametric faithfulness results.

The only source is HIWIN Ball Spline Technical Information P99TE01-2204,
April 2022 first edition, supplied through the manufacturer's 2026 URL in
sources.toml. PDF page N maps to printed page N-2 for PDF pages 4–36.
Ordering: printed p.5/PDF 7. RS/FS dimensions and drawings: p.25/PDF 27.
End machining and installation datums: p.28–29/PDF 30–31. No vendor CAD,
logos or photos were used. The dimension drawing was inspected as a local
single-page rendering; it is excluded from the repository.

`SP-20-2FS-400-500-C-S` means nominal shaft diameter 20, two FS nuts,
straight-groove length 400, total shaft length 500, normal accuracy C, solid S.
Omit the count for one nut. C/H/P accuracy is retained in metadata. Dimensions
are millimetres. Ordering lengths must be positive integers, groove length must
not exceed total length, and the groove region must fit the nuts. No catalogue
maximum length is asserted. The four-nut cap is an implementation limit.

The table drives the nominal shaft, nut outside diameter and overall length,
RS keyway width/depth/length, and FS flange diameter/thickness and four
counterbored mounting holes on their published bolt circle at 45 degrees.
Hollow shafts are rejected because the bore dimensions are absent. FSR rotary
and FBR/FBL compound splines are separate products outside this scope. Custom
end machining, preload, seals, material and surface-treatment requests have no
supported ordering suffix here and are rejected with a message.

## Not guaranteed

Ball tracks, ball circuits, the nut bore cross-section, retainers, seals,
retaining grooves and chamfers are not modelled. The bore is represented by the
nominal shaft diameter. The nominal shaft cylinder continues through both ends;
straight-groove length is ordering metadata, not a claimed groove shape. Nuts
are centered and packed without gaps; their absolute positions, keyway axial
position and flange direction are appearance, approximate. Lubrication diameter
d0 is transcribed, but holes are omitted because locations and depth are not
labelled. Material is unspecified. Accuracy grades do not simulate tolerances.
See generator.toml for the complete list; appearance is never dimension-checked.

## Verification and generated artifacts

Run tools/check and tools/preview on this folder through the dispatcher. The
parametric/ci.sh builds the model once, runs codes through Python and Rhai,
and writes faithfulness.json for the unchanged tools/parametric-verdict.
No passing SolidCraft results are claimed. Repository tools intentionally refuse
package export and index publication before every code passes; no checks or
published index entries have been fabricated to bypass that gate.
