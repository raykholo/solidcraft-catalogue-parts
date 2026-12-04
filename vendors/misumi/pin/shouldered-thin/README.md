# MISUMI Economy shouldered thin

Manufacturer source: catalogue HTML/image page 1068, cited with its printed spread in sources.toml. Every ordering row and material choice is in data/*.csv. No manufacturer CAD, photographs or logos are used.

Ordering syntax: `<type><D>-P<P>-L<L>`. The parser rejects unsupported sizes, options, increments and combinations with a message. codes.txt covers every table row and type. Configurable rows also exercise legal endpoint dimensions.

L is barrel length; overall length is L + T for a shouldered or flanged part. Compact outlines are the published H circle clipped at B. Counterbores open on the barrel side, as shown in the section view. Fixing grooves use the printed width/depth and midpoint; adhesive groove profiles are not dimensioned and are omitted.

The Python builder and expression-driven parametric model read the same tables. The parametric resolver is independent Rhai; the unchanged shared faithfulness harness builds and measures both forms, runs this family’s spec check, and compares refusal messages. `parametric/ci.sh OUTDIR` also exercises native parsing where supported. Model rules restrict fixed catalogue dimensions, free ranges, printed fixed lengths and the bore-dependent L + T limit.

Run `tools/check` and `tools/preview` for this folder on the current SolidCraft release. The data-only package export is registered; tools/export-package and tools/build-index retain their Checked requirement. This family is not published until every fixture passes. Generated provenance is produced by tools/provenance.

Not guaranteed: unlabelled chamfers, lead-in edge details and adhesive-groove profiles (appearance, approximate); manufacturing tolerances and surface finish are not represented by changing nominal geometry. No appearance estimate is dimension-checked.

Open verification: SolidCraft spec results, rendered preview and measured parametric faithfulness await CI. Independent review of the catalogue transcription remains required for Reviewed status.

The printed E-JBHUF5-P5-L3 example conflicts with the D5 row (P 2.20–3.00). The table takes precedence; that example is an explicit rejection fixture.
