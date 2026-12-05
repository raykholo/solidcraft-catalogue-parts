"""Refresh source-derived package metadata and provenance (no SolidCraft)."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
from vendors.misumi.spline.parametric import write_package


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out');a=ap.parse_args()
    root=Path(__file__).resolve().parents[3]
    folders=sorted(Path(__file__).parent.glob('*/generator.toml'))
    for manifest in folders:write_package(manifest.parent)
    subprocess.run([sys.executable,'tools/provenance',*[str(p.parent.relative_to(root)) for p in folders]],check=True,cwd=root)
    # Publication tools correctly refuse new families until real checks exist.
    for tool in ('tools/export-package','tools/build-index'):
        args=[sys.executable,tool]
        if tool.endswith('export-package'):args += [str(p.parent.relative_to(root)) for p in folders]
        result=subprocess.run(args,cwd=root,capture_output=True,text=True)
        print(tool+': '+result.stdout+result.stderr,flush=True)
    lint=subprocess.run([sys.executable,'tools/lint'],cwd=root,capture_output=True,text=True)
    print('tools/lint: '+lint.stdout+lint.stderr,flush=True)
    if a.out:
        output=root/a.out
        output.mkdir(parents=True,exist_ok=True)
        (output/'lint.log').write_text(lint.stdout+lint.stderr)
        for manifest in folders:
            folder=manifest.parent
            for path in [folder/'PROVENANCE.md',*(folder/'parametric/ball-spline').rglob('*')]:
                if path.is_file():
                    dest=output/path.relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
        for path in [root/'index/catalog.json',*root.glob('packages/misumi-spline-*.generator.json')]:
            if path.is_file():
                dest=output/path.relative_to(root);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)

if __name__=='__main__':main()
