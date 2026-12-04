"""Export the built generator/2 package with the shared package serializer."""
from pathlib import Path
import argparse
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.kit import package_files_json

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('output');a=ap.parse_args()
    pkg=HERE/'rotary-shaft'
    if not(pkg/'rotary-shaft.sc').is_file():raise SystemExit('build.py must create rotary-shaft.sc before package export')
    package_files_json(pkg,Path(a.output))
