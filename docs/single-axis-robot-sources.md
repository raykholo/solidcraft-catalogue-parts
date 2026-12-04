# MISUMI Economy single axis robot source coverage

The belt series below are implemented in `vendors/misumi/robot/`, with one
generator per series. Current-release geometric checks, rendered previews and
Python/native parametric comparisons remain pending; this inventory is not a
verification report.

The supplied extract of the manufacturer's *FA Economy series Products Catalog
2025* contains the following belt-driven series. Page numbers in the first
three columns below refer to the HTML/image sequence, not printed folios.
Ordering examples are transcribed from the ordering-example text. The primary
drawing for each series supplies its cited CSV rows. Independent catalogue
review is still required before any Reviewed guarantee is claimed.

| Series | Ordering page | Drawing pages | Supporting page | Published ordering example |
|---|---|---|---|---|
| E-MTB6 | 225 | 226 | 227 | E-MTB6-L40-100-BM-P10-C |
| E-MTB10 | 228 | 229–230 | 231 | E-MTB10-L32-300-L-P10-C |
| E-MTB14 | 232 | 233–234 | 235 | E-MTB14-L40-500-L-P20-C |
| E-MTB17 | 236 | 237–238 | 239 | E-MTB17-L40-800-L-P40-C |
| E-MTB22 | 240 | 241–242 | 243 | E-MTB22-L40-1000-L-P75-C |
| E-MCB5 | 244 | 245 | 246 | E-MCB5-L40-100-BM-P10-C |
| E-MCB6 | 247 | 248 | 249 | E-MCB6-L40-100-BM-P10-C |
| E-MCB10 | 250 | 251–252 | 253 | E-MCB10-L32-300-L-P10-C |
| E-MCB14 | 254 | 255–256 | 257 | E-MCB14-L40-500-L-P20-C |
| E-MCB17 | 258 | 259–260 | 261 | E-MCB17-L40-800-L-P40-C |
| E-MCB22 | 262 | 263–264 | 265 | E-MCB22-L40-1000-L-P75-C |
| E-MUTB40 | 266 | 267–268 | 269 | E-MUTB40-L90-100-L-P10-C |
| E-MUTB65 | 270 | 271–272 | 273 | E-MUTB65-L130-200-L-P40-C |
| E-MUTB80 | 274 | 275–276 | 277 | E-MUTB80-L200-300-L-P75-C |
| E-MUTB110 | 278 | 279–280 | 281 | E-MUTB110-L250-500-L-P75-C |

Sources use the manufacturer's HTML page URL:

`https://th.c.misumi-ec.com/book/THA_EconomySeries_e-catalog2025/files/basic-html/page<N>.html`

The corresponding page image URL is:

`https://th.c.misumi-ec.com/book/THA_EconomySeries_e-catalog2025/files/mobile/<N>.jpg`

For example, HTML page 226 has printed folio 01-189 and HTML page 282
has printed folio 02-001. Each eventual `sources.toml` must record the
printed folio read from its image as well as the HTML and image references.
No manufacturer images should be copied into tracked files.

## Scope gap

Pages 282–289 belong to Electric Grippers. They do not provide ball-screw
single axis robot drawings. The repeated sidebar entry “Single Axis Robots
Screw Drive” in the belt pages is a navigation heading, not a product table.
Ball-screw robot series, ordering examples, and dimensions cannot be inferred
from it. Ball-screw robots are outside the scope of this change.

## Modelling constraints established from the available sources

The ordering pages explicitly state that a motor is purchased separately.
They also state that custom motor brand Z requires supplied shaft and
installation dimensions. A future generator should reject Z with that reason
unless those dimensions become sourced inputs. Recommended motor model names
and power ratings do not establish a motor body's dimensions. Dashed motor
outlines in assembly drawings must not be treated as dimensioned motor bodies.

The first drawing (E-MTB6, page 226) includes BM and BW layouts, a stroke table,
carriage mounting and locating holes, and base mounting details. The primary
drawing image of every belt series was visually inspected. Text extraction
alone does not establish which drawing arrows belong to which feature. The
implemented scope and omitted features are recorded in each manifest.

## Validation and supported layouts

Each belt series has cited tables, a manifest and declarations, an ordering
parser and refusals, envelope geometry, an icon, measurement checks, and a
native configured parametric builder and comparison harness. The supported
layouts are BM/BW for E-MTB6, E-MCB5 and E-MCB6, and L for the other series.
Other motor orientations and custom Z motors are explicitly refused.
Generated provenance, exports and index entries must use the repository tools;
geometry, previews, every code and parametric equivalence still require the
prescribed checks. No Checked or identical verdict is claimed in advance.
