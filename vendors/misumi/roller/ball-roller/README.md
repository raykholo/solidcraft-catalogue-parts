# MISUMI Economy Ball rollers

Clean-room catalogue generator from MISUMI FA Economy series Products Catalog
2025, HTML pages 982, 983, 984, 985, 986, 987, 988, 989, 990, 991, 992, 993 and their published drawings.
Sources include the HTML URL, page image URL and printed page number.
No manufacturer CAD, logos or photos are included.

`data/catalogue.csv` contains 217 type/size configurations. Its dimensions
field records the printed drawing symbols; derived geometry is constructed from
those values. `codes.txt` reaches every configuration and lists rejected codes
with reasons. Ordering is case-insensitive and whitespace is trimmed.

The native Python form is `src/roller.py`; `src/check.py` measures closed bodies,
nominal feature bounds, bores, mounting-hole axes and thread designations for
every cited configuration. Appearance dimensions are excluded from checks; printed envelope dimensions
remain checked where a body also contains an approximate sheet thickness.
`parametric/ci.sh` builds the configuration model and compares every code against
the Python form using the shared runtime and tools/parametric-verdict.

## Not guaranteed

Balls, internals, springs, caps, seals and undimensioned contours are named
(appearance, approximate). No load, strength, fit tolerance or movement guarantee
is made. Teeth use nominal envelope discs; their involute profile is appearance.
Page 1009 bracket dimensions are absent, so bracket geometry is appearance-only.

## Ordering limits and catalogue ambiguities

Length inputs for placon rollers and free/sprocket rollers follow the table.
Free rollers accept tip lengths F/T and ML/MR taps where applicable. Sprocket
rollers accept F/T, SP and SH (SH only on stainless types). Other alterations
are explicitly refused; no alteration is silently discarded.

The wide roller-carrier table lists pitches 25/30/35 without an unambiguous
mapping to EX/FX/X in the supplied drawing. The pitch_mm input selects any of the three tabulated columns; the native
model exposes the same pitch parameter and drives its length accordingly. P25
is the initial illustration selection; this is not asserted as the
ordering-code pitch mapping. Other carrier types have labelled pitches.

The page 1011 examples conflict with the selection table: R42SS60 with t3/d14,
R44SS89 and R51S50 are refused. The tabulated combinations govern this generator.
The airflow unit example adds D to E-BCHAF; the part table does not. The table
spelling is accepted, and the conflicting example is not used as dimensional evidence.

## Verification

SolidCraft spec checks, rendered preview and parametric faithfulness must be
produced by CI. No passing result or guarantee level is fabricated. The package
and index exporters refuse unpublished generators below Checked; their normal
regeneration must follow successful engine checks.
