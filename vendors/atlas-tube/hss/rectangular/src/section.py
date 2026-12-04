"""Catalogue-only hollow section, extruded along X. Units in the tables are imperial."""
from pathlib import Path
from dataclasses import dataclass
import csv, math
DATA = Path(__file__).resolve().parents[1] / "data/sections.csv"
ROWS = {r["code"]: r for r in csv.DictReader(DATA.open())}
MESSAGE = "Not listed in the Atlas A500 table"
@dataclass
class Section:
    code: str
    row: dict
    length: float = 1000.0
    @property
    def w(self): return float(self.row.get("b_in", self.row.get("od_in"))) * 25.4
    @property
    def h(self): return float(self.row.get("h_in", self.row.get("od_in"))) * 25.4
    @property
    def t(self): return float(self.row["design_wall_in"]) * 25.4

def parse(code, length_mm=1000):
    if code not in ROWS: raise ValueError(MESSAGE)
    length_mm = float(length_mm)
    if not math.isfinite(length_mm) or not 1 <= length_mm <= 12000:
        raise ValueError("Length must be between 1 and 12000 mm")
    return Section(code, ROWS[code], length_mm)

def commands(s, parametric=False):
    cmds=[]
    def add(c, **p): cmds.append({"command":c,"params":p})
    add("component.create", name=s.code)
    if parametric:
        for name,val in [("width",s.w),("height",s.h),("wall",s.t),("length",s.length)]:
            add("parameters.add",name=name,expression=str(val),unit="mm")
    add("sketch.create",plane="YZ",name="Section")
    if "od_in" in s.row:
        add("sketch.circle.center",center=[0,0],diameter="width" if parametric else s.w)
        add("sketch.circle.center",center=[0,0],diameter="width - 2 * wall" if parametric else s.w-2*s.t)
    else:
        for inner in [False,True]:
            if parametric:
                x="width / 2" + (" - wall" if inner else "")
                y="height / 2" + (" - wall" if inner else "")
                pts=[[f"-({x})",f"-({y})"],[x,f"-({y})"],[x,y],[f"-({x})",y]]
            else:
                x=s.w/2-(s.t if inner else 0);y=s.h/2-(s.t if inner else 0)
                pts=[[-x,-y],[x,-y],[x,y],[-x,y]]
            add("sketch.line",points=pts,closed=True)
    add("sketch.finish")
    add("solid.extrude",distance="length" if parametric else s.length,name="HSS extrusion",body_name=s.code)
    if parametric:
        add("config.configure",params=["width","height","wall"],features=[])
        for code in ROWS:
            row=parse(code)
            add("config.row",name=code,values={"width":str(row.w),"height":str(row.h),"wall":str(row.t)})
        add("config.activate",row=s.code)
    return cmds

def parse_build(code, length_mm=1000):
    s=parse(code, length_mm)
    return s,commands(s)
