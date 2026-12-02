# Parametric keyless-bushing

One family feature plan is drawn once using named parameters. Every size/bore pair is a configuration row with exact catalogue values and feature suppressions. Rhai resolves the same grammar and table restrictions as Python; malformed options are refused. Catalogue tables and appearance metadata remain separate.

Run `bash ci.sh OUTDIR` from the repository root through the build queue or CI. This builds `model.sc`, runs every code in both forms, performs a saved-model parameter rebuild, writes `faithfulness.json` and runs native package parsing where supported. The unchanged `tools/parametric-verdict` judges equality. No result is assumed.
