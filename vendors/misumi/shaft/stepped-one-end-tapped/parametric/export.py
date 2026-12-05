"""Export the built generator/2 package with the shared package serializer."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.kit import package_files_json

if __name__ == '__main__':
    package = HERE / 'stepped-one-end-tapped'
    if not (package / 'shaft.sc').is_file():
        raise SystemExit('build.py must create shaft.sc before package export')
    package_files_json(package, Path(sys.argv[1]))
