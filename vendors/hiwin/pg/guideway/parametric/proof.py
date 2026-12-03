"""PG catalogue proof plan over the shared guideway measurement harness."""
from pathlib import Path
import runpy
import sys

SHARED = Path(__file__).resolve().parents[3] / "guideway-parametric"
sys.path.insert(0, str(SHARED))
import gw_model
from runtime.parametric.guideway import main
from vendors.hiwin.pg.guideway.parametric.model import series

PLANS = dict(
    rebuild=[
        ("length", "PGHH20CA1/2R1000ZAHI/II", {"length": "1240 mm"}, "PGHH20CA1/2R1240ZAHI/II"),
        ("blocks", "PGHW25CC1/1R640ZAPI/I", {"blocks": "2"}, "PGHW25CC1/2R640ZAPI/I"),
        ("sensor blocks", "PGHH20CA1/2R1000ZAHI/II", {"sensor_blocks": "2"}, "PGHH20CA2/2R1000ZAHI/II"),
    ],
    insert=("PGHH-CA-20", "PGHH20CA1/1R400I/I"),
)

if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    selected = series()
    main(selected, PLANS, Path(__file__).resolve().parent, out / "harness")
    # The shared converter's registry change is confined to this PG proof process.
    gw_model.SERIES[selected.key] = selected
    sys.argv = [str(SHARED / "gw_faith.py"), selected.key, str(out / "harness"), str(out / "faithfulness.json")]
    runpy.run_path(str(SHARED / "gw_faith.py"), run_name="__main__")
