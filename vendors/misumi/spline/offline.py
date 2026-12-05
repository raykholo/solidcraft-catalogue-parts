"""Offline validation entry point; all output stays in the requested directory."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from vendors.misumi.spline.refresh import main as refresh


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);a=ap.parse_args()
    output=Path(a.out);output.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parents[3]
    temporary=(output/'tmp').resolve();temporary.mkdir(parents=True,exist_ok=True)
    os.environ['TMPDIR']=str(temporary)
    commands=[['-m','vendors.misumi.spline.refresh','--out',str(output)],
              ['-m','compileall','-q','vendors/misumi/spline','runtime/package_export'],
              ['tools/test-parametric-runtime'],
              ['tools/provenance','--check'],['tools/lint'],['tools/export-package','--check'],['tools/build-index','--check']]
    summary=[]
    for i,args in enumerate(commands):
        result=subprocess.run([sys.executable,*args],cwd=root,capture_output=True,text=True)
        (output/f'{i}.log').write_text(result.stdout+result.stderr)
        summary.append(dict(command=[sys.executable,*args],exit=result.returncode))
        print(' '.join(args)+': '+str(result.returncode),flush=True)
    (output/'summary.json').write_text(json.dumps(summary,indent=2))
    # The log/report and generated metadata are returned even for failures.

if __name__=='__main__':main()
