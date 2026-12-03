"""Build the PG parametric envelope using the shared guideway model."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'guideway-parametric'))
import gw_build
from vendors.hiwin.pg.guideway.parametric.model import series
if __name__ == '__main__':
    gw_build.build(series(), Path(__file__).resolve().parent, Path(sys.argv[1]))
