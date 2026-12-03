"""Run the shared identity proof for every capped size and rejection."""
import importlib
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime.parametric.harness import Harness, main
tube = importlib.import_module("vendors.misumi.tube.heat-shrink.src.tube")

def support(harness, result, code):
    facts = result["properties"]["facts"]
    return tube.Part(result["properties"]["part_number"], facts, float(result.get("parameters", {}).get("length", "100 mm").split()[0]))

if __name__ == "__main__":
    h = Harness(HERE.parent, HERE / "heat-shrink", "heat-shrink.sc", support, [],
                [("MTUBE-GAP-5.72", "MTUBE-GAP-7.44"), ("MTUBE-GAP-7.44", "MTUBE-GAP-10.85")], [])
    main(h, "misumi.tube.heat-shrink", [])
