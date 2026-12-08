"""Catalogue-driven support housings. Axis Z; square bases sit at Y=0."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

class CodeError(ValueError):
    """Unsupported catalogue ordering code."""

TABLE = {r["code"]: r for r in read_csv(Path(__file__).resolve().parents[1] / "data/dims.csv")}
ERROR = "Unsupported support-unit code or option; use a listed catalogue code without SET or alterations."

@dataclass
class Support:
    code: str
    dims: dict

    @property
    def description(self):
        return f"MISUMI Economy ball screw support housing {self.code}; S45C equivalent; Black Oxide. Internal bearings and loose accessories omitted."

def parse(code):
    c = code.strip().upper()
    if c not in TABLE:
        raise CodeError(ERROR)
    r = TABLE[c]
    return Support(c, {k: v if k in ("code", "shape", "source", "page", "status") else num(v) for k, v in r.items()})

def commands(s):
    d = s.dims
    out = []
    def add(c, **p): out.append(dict(command=c, params=p))
    add("component.create", name=s.code)
    if d["shape"] == "round":
        add("solid.cylinder", diameter=d["D"], height=d["L"], axis="Z", base=[0, 0, 0], body_name=s.code, name="Pilot")
        add("solid.box", length=d["B"], width=d["B"], height=d["flange"], corner=[-d["B"]/2, -d["B"]/2, d["F"]], operation="join", targets=[s.code], name="Flange (appearance, approximate)")
        positions = [(x*d["P"]/2**1.5,y*d["P"]/2**1.5) for x,y in ((1,1),(-1,1),(-1,-1),(1,-1))]
        axis, start, length = "Z", d["F"], d["flange"]
        bore_y = 0
    else:
        add("solid.box", length=d["B"], width=d["H"], height=d["L"], corner=[-d["B"]/2,0,0], body_name=s.code, name="Housing")
        if d["shape"] == "square":
            for sign in (-1,1):
                x = -d["B"]/2 if sign < 0 else d["B1"]/2
                add("solid.box", length=(d["B"]-d["B1"])/2, width=d["H"]-d["H1"], height=d["L"], corner=[x,d["H1"],0], operation="cut", targets=[s.code], name=f"Shoulder {sign}")
        zs = [d["L"]/2] if not d["C1"] else [d["C2"], d["C2"]+d["C1"]]
        positions = [(sign*d["P"]/2,z) for sign in (-1,1) for z in zs]
        axis, start, length = "Y", 0, d["H"] if d["shape"] == "low" else d["H1"]
        bore_y = d["h"]
    bore = d["V"] or d["d"]
    add("solid.cylinder", diameter=bore, height=d["L"], base=[0,bore_y,0], axis="Z", operation="cut", targets=[s.code], name="Bearing seat" if d["V"] else "Shaft opening (appearance, approximate)")
    for i,(x,y) in enumerate(positions):
        base = [x,y,start] if axis == "Z" else [x,start,y]
        add("solid.cylinder", diameter=d["d1"], height=length, base=base, axis=axis, operation="cut", targets=[s.code], name=f"Mounting hole {i}")
        if d["d2"]:
            base = [x,y,start+length-d["depth"]] if axis == "Z" else [x,length-d["depth"],y]
            add("solid.cylinder", diameter=d["d2"], height=d["depth"], base=base, axis=axis, operation="cut", targets=[s.code], name=f"Counterbore {i}")
    add("component.metadata.set", component=s.code, part_number=s.code, description=s.description, material="S45C equivalent; Black Oxide")
    add("document.metadata.set", values={"part_number":s.code,"description":s.description})
    return out

def parse_build(code):
    s=parse(code)
    return s,commands(s)
