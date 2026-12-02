#!/usr/bin/env python3
"""Offline file generation for this generator, separate from all SolidCraft runs.

Use --out for a the build queue output tree. Existing codes and rejection reasons are
preserved; the deterministic catalogue row sweep is added. Provenance is always
produced by tools/provenance; export/index publish gates are never bypassed.
"""
import argparse
import importlib.util
import shutil
import subprocess
import sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import build

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path)
    a = ap.parse_args()
    target = (a.out / HERE.parent.relative_to(ROOT)) if a.out else HERE.parent
    target.mkdir(parents=True, exist_ok=True)
    build.write_package(target/'parametric/timing-pulley')
    existing = (HERE.parent/'codes.txt').read_text().split('# Catalogue dimension-row and bore-endpoint sweep', 1)[0].splitlines()
    codes = {line.split('#')[0].strip() for line in existing if line.strip() and not line.startswith('#')}
    added = [c for c in build.p.candidates() if c not in codes]
    (target/'codes.txt').write_text('\n'.join(existing + ['# Catalogue dimension-row and bore-endpoint sweep'] + added)+'\n')
    # Provenance counts are computed against the exact regenerated code sweep.
    if target != HERE.parent:
        shutil.copyfile(target/'codes.txt', HERE.parent/'codes.txt')
    relative = str(HERE.parent.relative_to(ROOT))
    subprocess.run([sys.executable, 'tools/provenance', relative], cwd=ROOT, check=True)
    if target != HERE.parent:
        shutil.copyfile(HERE.parent/'PROVENANCE.md', target/'PROVENANCE.md')
    report = target/'generation.txt' if a.out else ROOT/'.lane/pulley-generation.txt'
    report.parent.mkdir(parents=True, exist_ok=True)
    with report.open('w') as out:
        for command in [[sys.executable, 'tools/export-package', relative, '--out', str((a.out or ROOT)/'packages')],
                        [sys.executable, 'tools/build-index']]:
            result = subprocess.run(command, cwd=ROOT, text=True, stdout=out, stderr=subprocess.STDOUT)
            out.write(f'Exit {result.returncode}: {" ".join(command)}\n')
    print(f'Wrote {len(added)} additional valid row/option codes and the resolver tables; publication gates recorded in {report}')
