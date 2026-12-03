"""Build parameter-driven open and capped tubes for all cited configurations."""
import sys
import shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime.table import read_csv, num
from runtime.parametric.kit import build_model

def build():
    pkg = HERE / "heat-shrink"
    data = HERE.parent / "data" / "capped.csv"
    shutil.copyfile(data, pkg / "tables" / "capped.csv")
    rows = read_csv(data)
    columns = ["bore", "wall", "inner_length", "length"]
    keys = ["D", "T", "l", "L"]
    cmds = []
    def add(c, **kw):
        cmds.append({"command": c, "params": kw})
    for name, key in zip(columns, keys):
        add("parameters.add", name=name, expression=rows[0][key], unit="mm")
    add("parameters.add", name="capped", expression="1", unit="")
    add("component.create", name="Heat shrink tube")
    add("solid.cylinder", diameter="bore + 2 * wall", height="length", axis="X", name="Tube", body_name="Tube")
    add("solid.cylinder", diameter="bore", height="inner_length * capped + length * (1 - capped)", axis="X", operation="cut", targets=["Tube"], name="Blind bore")
    configurations = [(r["size"], {"param:" + n: str(num(r[k])) for n, k in zip(columns, keys)}) for r in rows]
    for _, values in configurations:
        values["param:capped"] = "1"
    open_rows = read_csv(HERE.parent / "data" / "open.csv")
    for r in open_rows:
        configurations.append((r["code"], {"param:bore": r["D"], "param:wall": r["T"], "param:inner_length": "100", "param:length": "100", "param:capped": "0"}))
    build_model(pkg, "heat-shrink.sc", cmds, columns + ["capped"], [], configurations, lambda ids: [], rows[0]["size"])

if __name__ == "__main__":
    build()
