# HIWIN CRG guideway

Catalogue envelopes for roller guideway rails, individual blocks, and rails with blocks. Source: HIWIN *Linear Guideways*, G99TE24-2410 (2024), printed pp.172–186 (source S210). No vendor CAD is used.

| Block | Sizes | Loads | Mount |
|---|---|---|---|
| CRGH square | 15–65 catalogue sizes | C; H from size 20 | A |
| CRGL low square | 15–55 catalogue sizes | C; H from size 20 | A |
| CRGW flange | 15–65 catalogue sizes | C; H from size 20 | C |

The 43 block variants come from pp.183–185. Size 15 has no H load row; CRGL65 has no row. Rail mounting is R, from the top. Rail lengths use the printed 100–4000 mm range and the inherited symmetric drilling convention; lengths that cannot satisfy that convention are rejected with an explanation.

Examples:

- `CRGW35CC2R1640ZAPII+KK+CS`: two flange blocks, matched rail set marker II, ZA preload, P accuracy, KK dust protection and cover strip.
- `CRGL25HAZAP+SS+CS`: individual low square super-heavy block.
- `CRGR25R1240P+CS`: rail with cover strip.
- `CRGR25R1240P`: rail without cover strip.

Dust codes SS, ZZ, DD and KK select the unparenthesised overall block length from Table 2-10-17, p.179. At most one dust code is accepted. Rail-only codes accept CS only. Special E blocks/rails, bottom-mounted rails, duplicate options and other accessories are rejected. Accuracy and preload are recorded, with no tolerance or contact-mechanics simulation.

The dimensioned model contains the rail envelope, drilled mounting holes, block steel envelopes and mounting threads. Python appearance mode adds chamfers, raceway approximations, caps/seals, grease nipples, finishes and rail screws. With CS, it adds a cover-strip appearance body using published HC for its top height; its width and outline are approximate. End jigs are omitted. Every appearance body or feature is named `(appearance, approximate)` and is excluded from dimensional checks.

See `generator.toml` for all limitations, `sources.toml` and `data/` for citations, and `parametric/` for the corresponding dimensioned model. Preview and SolidCraft checks are produced by the dispatcher.
