"""Catalogue row driven envelope model; appearance values are separate."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data"
TYPE = "E-" + DATA.parent.name.upper()
ROWS = {int(r["stroke"]): {k: num(v) if k not in ("source", "page", "status", "lead_choices") else v for k,v in r.items()} for r in read_csv(DATA / "dimensions.csv")}
APP = {r["key"]: float(r["value"]) for r in read_csv(DATA / "appearance.csv")}
ERROR = "Unsupported code: use an unambiguous catalogue stroke and lead, BC direct mounting, listed Panasonic power and sensor C or D; custom motors and folded mounting are unsupported"
@dataclass
class Robot:
    code: str
    d: dict
    @property
    def description(self): return self.code + "; screw drive robot; simplified enclosure, cover and motor envelope (appearance, approximate); motor sold separately"
def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(re.escape(TYPE) + r"-L(\d+)-(\d+)-BC-P(\d+)-[CD]", code)
    if not m: raise ValueError(ERROR)
    lead,stroke,power = map(int,m.groups())
    d = ROWS.get(stroke)
    if not d or lead not in [int(x) for x in d["lead_choices"].split("|")] or power != d["power"]: raise ValueError(ERROR)
    return Robot(code, d)
def commands(s):
    d=s.d; a=APP; c=[]
    def add(cmd, **p): c.append({"command":cmd,"params":p})
    add("component.create", name=s.code)
    def box(name,x,y,z,l,w,h):
        add("solid.box", length=l,width=w,height=h,corner=[x,y,z],name=name,body_name=name)
    z=d["height"]-d["depth"]-2*a["cover_thickness"]
    box("Body (appearance, approximate)",0,-d["width"]/2,0,d["length"],d["width"],z)
    box("Cover (appearance, approximate)",0,-d["width"]/2,z,d["length"],d["width"],a["cover_thickness"])
    box("Slider (appearance, approximate)",d["origin"]-d["table_length"]/2,-d["hy"]/2-a["cover_thickness"],z+a["cover_thickness"],d["table_length"],d["hy"]+2*a["cover_thickness"],d["height"]-z-a["cover_thickness"])
    box("Motor envelope (appearance, approximate)",-a["motor_length"],-a["motor_width"]/2,0,a["motor_length"],a["motor_width"],a["motor_width"])
    for x in (-d["hx"]/2,d["hx"]/2):
        for y in (-d["hy"]/2,d["hy"]/2):
            add("solid.cylinder", diameter=d["thread"],height=d["depth"],base=[d["origin"]+x,y,d["height"]-d["depth"]],axis="Z",operation="cut",targets=["Slider (appearance, approximate)"],name="Nominal table bore (appearance, approximate)")
    add("component.metadata.set",component=s.code,part_number=s.code,description=s.description,material="Aluminum alloy")
    add("document.metadata.set",values={"part_number":s.code,"description":s.description})
    return c
def parse_build(code):
    s=parse(code); return s,commands(s)
