# Workshop generator releases

`tools/workshop` builds each Checked (or higher) generator with a
`parametric/<id>/generator.toml` package. It does not run SolidCraft or vendor
build scripts. The committed parametric model and tables must already exist.
Missing required files refuse the release, rather than silently omitting a family.

Outputs in `dist/workshop/` are `<id>-<generator-version>.zip`, its `.zip.sha256`,
`<id>.json`, and the repository `index.json`. Each zip contains one `<id>/` folder
with the version-2 manifest, model, optional Rhai script and CSV tables. It also
contains `sources.toml`, a freshly rendered provenance report and the original
cited data under `provenance/data/`. Existing per-configuration source, page and
status entries and table columns are preserved byte for byte; catalogue statuses
such as `labelled` in the original data are not promoted to an engine review badge.
No vendor images, logos, host programs or build scripts are included.

Archives sort entries, fix permissions and use the commit timestamp (or
`SOURCE_DATE_EPOCH`). Generator versions name assets; the repository library
version names the release tag, matching the existing parts-library workflow.
Bump generator versions when their payload changes. Never replace an already
published asset with different bytes at the same version.

```
tools/workshop --check       # no output files or SolidCraft required
tools/test-workshop          # focused Python unittest checks
tools/workshop --tag v0.1.0  # version must match library.toml
```

The structural validator ports the upstream reader's id, paths, required files,
manifest/script/table byte caps, counts, parameter ranges, row statuses and pages.
It uses the repository's Python template parser. It does not compile Rhai, evaluate
the model, or prove engine equivalence; those remain engine validation tasks.
The whole-tree generator workflow runs the structural check and unit test; the
release workflow attaches archives, digests and JSON manifests alongside the
existing parts-library artifacts.

## Listing choices and upstream dependencies

RFC 0017 section 4.2 has a short listing separate from a package manifest.
These JSON files are proposed listing submissions plus release metadata, not a
claim to match a finalized Workshop generator schema. They use `kind: generator`,
`id` equal to the folder manifest id, `label` from its name, `licence` as in the RFC,
and `min_host_version` as in upstream-plugins.md. `code.pattern` combines the
host generator's declared regex patterns; `code.examples` includes distinct valid
`codes.txt` lines without their options or rejection lines. These are discovery
metadata; the package's field templates and Rhai remain authoritative for parsing.
Sources use the RFC's title/URL shape with source ids and pages added. Release
metadata records the tag, asset URL, SHA-256 and size. The repository index embeds
all individual listings. No runtime, capabilities or plugin entry is invented for
the folder engine, which supersedes the RFC's earlier WASM generator sketch.

`ENGINE_MIN_SOLIDCRAFT = "0.55.0"` in `tools/workshop` is the single compatibility
constant to confirm when the first engine-bearing release is known. The engine
currently reads folders, not zip archives: extract the id folder into the engine's
generators directory or pass its folder path. Workshop downloading, archive
installation and the final generator listing schema still need upstream support.
The current tree also lacks `qe-guideway.sc` referenced by the QE package; the
whole-tree check and release intentionally fail until that model is supplied.

Once the repository and release assets are public and the engine release and
listing schema are confirmed, publish a version tag, then submit each listing
through the Workshop publisher flow (or an index pull request). Confirm hashes
against the release assets. Listing submission is a maintainer action. The Workshop
owns review, tier assignment and signing of its index snapshot; this repository
produces hashes and an unsigned index, and does not sign or claim Community status.
Later versions require a new release and listing update. The Checked provenance
level describes the recorded host generator checks, not a new engine model check.
