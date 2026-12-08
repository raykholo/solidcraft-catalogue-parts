# Parameter-driven catalogue form

Run `bash parametric/ci.sh OUTPUT` from the repository root, using the generator's
full path and an output directory under `.lane/`.

The package has one configuration per thread size and series. `sizes.csv` contains
catalogue dimensions, thread designations and `needs_review` status. Length, point
and drive are resolver parameters. Suppression rules select five shared point
profiles, two socket cuts and two knurl patterns. One thread feature is shared.
Knurled cups use the ordinary cup profile. Thread picking coordinates remain
literal as required by the host API.

`expressions.py` exports arithmetic from the existing Python geometry function;
the resolver calculates coordinates at the requested length, including short
socket engagement, chamfer limits and cone-angle thresholds. Duplicate coordinate
expressions share parameters to stay within the generator's map and source limits.
No coordinate table grows with the number of lengths or point/drive combinations.

Run `python3 vendors/camcar/socket/set-screw/parametric/check_size.py` for an offline
command capture, table-size check, fixture coverage and coordinate parity check.
With `RHAI_RUN` or `rhai-run` available it also resolves every fixture through the
real Rhai engine. Without that host, it reports that resolution is still pending.
`run_codes.py` compares independent Python and saved parametric builds, including
configuration changes; `ci.sh` retains the native parser and faithfulness checks.
SolidCraft build and rebuild results remain release-check artifacts.
