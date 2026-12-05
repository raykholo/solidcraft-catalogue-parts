# How updates flow

Three things change this repository: a new SolidCraft release, a change to a generator (new, fixed, or a new catalogue
edition), and a release of the parts library. Each has one path, and every path ends in the same gate: the Checked level
(`runtime/provenance.py`, `badge()`).

## The gate: Checked

A generator is **Checked** when every valid code in its `codes.txt` passes its spec check on the **newest SolidCraft release
in the matrix that has results for it**, and its preview, provenance, index entry and lint are clean. Results live in the
generator's `checks/<SolidCraft version>/` folder, one file per code, each row citing the catalogue page it checks.

Misses on an older release in the matrix are recorded in that release's `checks/` folder and do not lower the level (for
example, 0.50.0 integrates curved and annular face areas about 0.2-1% small). Only Checked generators go in a library release.

## 1. A new SolidCraft release

1. **Measure it on main.** Run every generator's spec check and, for parametric generators, the package-versus-Python
   faithfulness check, on the new release's published Linux build. Record pass/total per generator.
2. **Fix what it breaks.** Each failure is a generator change (section 2), with the failing rows quoted in its pull request.
   A failure that is SolidCraft's fault, not the generator's, goes to SolidCraft as a ticket with a reproducing design, and
   the generator keeps its level on the previous release until it is fixed.
3. **Add it to the matrix.** One pull request adds the version to `.github/workflows/generator.yml` (`sc_ver`) and
   `.github/workflows/parametric.yml` (`versions`) and to `docs/parametric-runtime.md`. Merge it once step 1 shows main
   passes; from then on the new release is the one behind the Checked level.
4. **Nightly.** Both workflows run the whole matrix on main every night (02:17 and 02:47 UTC). A red night opens the same
   loop: quote the rows, fix the generator, merge.
5. **Retire old releases** with the same kind of pull request, removing the version from both workflows.

## 2. A generator change

New generators, fixes, and new catalogue editions all take this path. Rules: `CONTRIBUTING.md`.

1. **Sources.** Data comes from the manufacturer's published catalogue pages only, cited per row (`sources.toml`, page
   numbers in `data/`). Never vendor CAD files, never GPL or LGPL code, never logos.
2. **One generator per pull request.** Commit subjects start with the generator id; the pull request raises the
   generator's `version` in `generator.toml`.
3. **Results come with the change.** `tools/check <generator>` on every release in the matrix, with the new
   `checks/<version>/` files committed, plus the preview. `tools/lint` and `tools/build-index` refuse a generator without
   them.
4. **Pull request CI** (`quick.yml`) runs the whole-tree checks that need no SolidCraft: versions, provenance, lint,
   index, package export and equivalence, Workshop limits, the runtime contract suite, and privacy.
5. **Merge** when the quick checks are green and the committed results make the generator Checked. On merge, `tag.yml`
   tags the commit `<generator id>/v<version>`.
6. **A new catalogue edition** is a data change: update the tables and their page citations, bump `version`, re-run the
   checks.

## 3. A library release

1. Bump `version` in `library.toml`.
2. `tools/release` packs every valid code of every Checked generator as a native design and a STEP file, spec-checks each
   file it packs, and refuses on any failure (see `docs/parts-library.md`).
3. Push tag `v<version>`; `release.yml` rebuilds the zip, its `.sha256` and the manifest, and attaches them to the GitHub
   release.
4. Open a pull request on the SolidCraft parts index that changes `release` in `libraries/raykholo/catalogue-parts.json`.
   The index's CI downloads the asset and checks its hash and contents. A maintainer reviews it.

## Licences and attribution

- The code is Apache-2.0 (`LICENSE`, `NOTICE`).
- Each generator's `PROVENANCE.md` names the catalogue it was read from, the edition and the pages, and shows the Checked
  level with its SolidCraft release. The same text ships as that folder's `README.md` in the library release.
- Dimensions are facts read from published catalogues; no manufacturer drawing, model or artwork is copied.
