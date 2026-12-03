# Editable chain packages

Run `build.py --out OUTPUT` through the normal worker to emit five native
`solidcraft-generator/2` packages, one each for C-CHE, C-CHEL, C-CHET,
E-JNT-L and E-JNT-T. Each package contains a source-driven sizes table,
Rhai resolver, configuration rows and an editable model. Plain-chain link
counts drive the two-pitch body pattern. The two attachment topologies and
the two single-pitch joint topologies have separate packages.

The model uses the same geometry expressions as the Python builder. No
faithfulness result is claimed until SolidCraft executes the package and
compares every codes.txt entry. Range enforcement on arbitrary direct
parameter edits remains unverified; ordering-code resolution enforces counts.

Resolver-only verification (no geometry build):

```
python3 parametric/build.py --tables-only --out OUTPUT
python3 parametric/parity.py OUTPUT
```

Run these from the generator directory with the repository runtime available.
The 420 cases compare accepted configurations/counts and exact refusal reason
and text across all five families, including unavailable family/size pairs,
fixed-count attachment orders, odd counts and range boundaries. This does not
claim engine no-template message parity or geometric faithfulness.

`parametric/ci.sh OUTDIR` is the entry point discovered by the shared
parametric workflow. It builds all five packages beneath OUTDIR, runs the
420-case resolver parity sweep, then uses `runtime.parametric.harness.Harness`
to build every codes.txt entry in Python and insert its resolved package row.
The unchanged catalogue check runs on both forms; the inserted check input
comes from copied package CSVs and Rhai's configuration/count, without parsing
the code in Python. Rejected codes compare exact messages, including no-match
diagnostics. Each topology also switches size on an existing model; the plain
chain changes link count as well. Results and the common `faithfulness.json`
are written under OUTDIR for `tools/parametric-verdict`.

Last, `runtime.parametric.native_parse` sends every codes.txt entry through
the host's own `generator.parse` on the package of its family (the longest
package folder name that prefixes the code); a host without `generator.parse`
records the sweep as blocked. No geometric equality or direct-edit range enforcement is claimed before the
host checks run. The workflow skips draft pull requests; use its manual entry
point or mark the pull request ready when host validation is wanted.
