# The parts-library release (SolidCraft parts index, Workshop)

SolidCraft's Parts Library panel and the Workshop (workshop.solidcraft.io) list parts libraries from the community index
`tangency-labs/solidcraft-parts`. A library there is a GitHub release `.zip` in the author's own public repository plus one manifest
file in the index (`libraries/<publisher>/<library>.json`); the Workshop reads the index every hour and lists the library under
`/part/<publisher>/<library>`. It does not copy the zip: clients download the release asset and check its SHA-256.

This repository ships such a release. The generators themselves (Python, host-side) never go in it: the index allows parts,
pictures and notes only, never programs or scripts. What goes in is their output, every valid code of every Checked generator's
`codes.txt`, as a native design and a STEP file, each spec-checked on the file shipped.

## Make a release

The whole path from a SolidCraft release or a generator change to a listed library release: `docs/update-flow.md`.


```
tools/release                 # -> dist/catalogue-parts-<version>.zip, .zip.sha256, dist/raykholo/catalogue-parts.json
tools/release --keep          # also keep the unpacked folder to look at
```

- `library.toml` holds the library's id (`raykholo.catalogue-parts`), name, licence, description, tags and `version`.
  Bump `version` for every release; the tag is `v<version>`.
- `tools/release` refuses when any packed code fails its spec check, when no generator is Checked, when the folder breaks the
  index's rules (no scripts, no symbolic links, at least one part), or when the manifest does not match
  `schema/parts-library.schema.json` (a copy of the index's schema).
- The zip is reproducible: sorted entries, the commit time as every timestamp.
- `min_solidcraft` is the SolidCraft release the designs were built and checked with (`SC_VER`).
- `.github/workflows/release.yml` does the same on a pushed tag and attaches the zip, its `.sha256` and the manifest to the
  GitHub release.

Layout of the zip:

```
catalogue-parts-0.1.0.zip
└── Catalogue parts/
    ├── README.md  LICENSE
    ├── HIWIN/MG rail-set/      MGN12H2R300Z0C.sc  MGN12H2R300Z0C.step  ...  README.md (its PROVENANCE.md)  preview.png
    ├── HIWIN/HG guideway/
    └── MISUMI/HFS extrusion/  SFJ shaft/  HNT t-nut/  ...
```

## List it (after the move to tangency-labs)

Not submitted yet, on purpose. The index's CI checks that `repo` is a public repository owned by `publisher`, and a library's id
(`<publisher>.<library>`) never changes once listed. The repository moves to `tangency-labs` first (next section) and is
listed only after that, as `tangency-labs.catalogue-parts`. Then:

1. Push tag `v<version>`; the release workflow publishes the release.
2. Fork `tangency-labs/solidcraft-parts`, add the release's `catalogue-parts.json` as
   `libraries/tangency-labs/catalogue-parts.json`, open a pull request. CI there downloads the asset and checks its hash and
   contents; a maintainer reviews the provenance.
3. Every later release: bump `version`, tag, and open a pull request that changes `release` in the manifest.

## Move to tangency-labs

The repository lives under `raykholo` until it is transferred to the `tangency-labs` organisation. Checklist:

**Who does what**
- The repository owner starts the transfer (Settings, Transfer ownership, new owner `tangency-labs`).
- An owner of the `tangency-labs` organisation (bherbruck) accepts it; the organisation must allow repository transfers in and
  the transferring account needs permission to create repositories there.

**What changes, in one pull request right after the transfer**
- `library.toml`: `publisher = "tangency-labs"`, `repo = "tangency-labs/solidcraft-catalogue-parts"`, `homepage` likewise.
  The library id becomes `tangency-labs.catalogue-parts`; nothing was listed under the old id, so nothing breaks.
- `.github/workflows/release.yml`: the release notes and assets are read from `dist/raykholo/`; change to `dist/tangency-labs/`
  (or `dist/*/`).
- `docs/parts-library.md`: the id and manifest path above (`raykholo.catalogue-parts` -> `tangency-labs.catalogue-parts`,
  `dist/raykholo/` -> `dist/tangency-labs/`).
- `.github/CODEOWNERS`: add the organisation's maintainers or a team next to `@raykholo`.
- `docs/clean-room-review.md`: the note on where the account name `raykholo` appears.

**What carries over by itself**
- Issues, pull requests, releases, tags and Actions history move with the repository; GitHub redirects the old URLs and
  `git` remotes, but update local remotes anyway.
- The workflows use only the built-in `github.token`; there are no repository secrets to recreate. Branch protection rules
  and required checks move with the repository; re-check them after the transfer.

**What to check after**
- Both workflows download SolidCraft from the official `tangency-labs/solidcraft` releases, so the release matrix does not
  depend on any fork. Only the manual `solidcraft_run` input of `.github/workflows/parametric.yml` (testing an unreleased
  SolidCraft pull-request build) reads a run artifact from the public `raykholo/solidcraft`; it keeps working from any owner.
- The Workshop and the parts index only learn about the library from the index pull request, so no listing has to be moved.
- Run the release workflow once on a test tag before the first real `v<version>` tag.
