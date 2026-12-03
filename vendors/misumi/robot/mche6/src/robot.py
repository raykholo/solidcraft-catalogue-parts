"""Catalogue row driven envelope model; appearance values are separate."""
from dataclasses import dataclass
from pathlib import Path
import re
import math
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data"
TYPE = "E-" + DATA.parent.name.upper()
ROWS = {int(r["stroke"]): {k: num(v) if k not in ("source", "page", "status", "lead_choices") else v for k,v in r.items()} for r in read_csv(DATA / "dimensions.csv")}
APP = {r["key"]: float(r["value"]) for r in read_csv(DATA / "appearance.csv")}
LAYOUT = {r["key"]: int(r["value"]) for r in read_csv(DATA / "layout.csv")}
INTERFACES = {r["key"]: r for r in read_csv(DATA / "interfaces.csv")}
FOLDED = {(r["mount"],int(r["stroke"])): {k: num(v) if k not in ("source","page","status","lead_choices","mount") else v for k,v in r.items()} for r in read_csv(DATA / "folded.csv")}
ERROR = "Unsupported code: use an unambiguous catalogue stroke and lead, BC/BL/BR/BM mounting, listed motor power and sensor C or D; custom motor interfaces are unsupported"
@dataclass
class Robot:
    code: str
    d: dict
    @property
    def description(self): return self.code + "; screw drive robot; simplified enclosure, cover and motor envelope (appearance, approximate); motor sold separately"
def parse(code):
    code = code.strip().upper()
    m = re.fullmatch(re.escape(TYPE) + r"-L(\d+)-(\d+)-(B[CLRM])-([PMYT])(\d+)-[CD]", code)
    if not m: raise ValueError(ERROR)
    lead,stroke = map(int,m.groups()[:2])
    mount=m.group(3); brand=m.group(4); power=int(m.group(5))
    d = ROWS.get(stroke) if mount=="BC" else FOLDED.get((mount,stroke))
    if not d or lead not in [int(x) for x in d["lead_choices"].split("|")] or f"{brand}{power}" not in INTERFACES: raise ValueError(ERROR)
    d=dict(d)
    if mount=="BC": d.update(mount=mount,fold_width=d["width"],fold_height=d["height"],fold_y=-d["width"]/2,fold_z=0)
    d["motor_x"]=-APP["cover_thickness"] if mount=="BC" else APP["cover_thickness"]
    d["envelope_x"]=-APP["motor_length"] if mount=="BC" else APP["cover_thickness"]
    d["motor_y"]=0 if mount=="BC" else d["fold_y"]+d["fold_width"]/2
    d["motor_z"]=d["height"]/2 if mount=="BC" else d["fold_z"]+d["fold_height"]/2
    interface=INTERFACES[f"{brand}{power}"]
    d.update({"motor_"+k:float(interface[k]) for k in ("pcd","pilot","thread")})
    d["motor_page"]=interface["page"]
    return Robot(code, d)
def table_x(d):
    outer=(-d["hx"]/2,d["hx"]/2)
    return outer+(-d["inner_hx"]/2,d["inner_hx"]/2) if LAYOUT["eight_top_holes"] else outer
def base_y(d):
    return (0,) if LAYOUT["single_base_row"] else (-d["base_y"]/2,d["base_y"]/2)
def commands(s):
    d=s.d; a=APP; c=[]
    def add(cmd, **p): c.append({"command":cmd,"params":p})
    add("component.create", name=s.code)
    def box(name,x,y,z,l,w,h):
        add("solid.box", length=l,width=w,height=h,corner=[x,y,z],name=name,body_name=name)
    z=d["height"]-d["depth"]-2*a["cover_thickness"]
    box("Body (appearance, approximate)",0,-d["width"]/2,0,d["length"],d["width"],z)
    box("Cover (appearance, approximate)",0,-d["width"]/2,z,d["length"],d["width"],a["cover_thickness"])
    box("Slider (appearance, approximate)",d["origin"]-d["table_length"]/2,-d["table_width"]/2,z+a["cover_thickness"],d["table_length"],d["table_width"],d["height"]-z-a["cover_thickness"])
    box("Folded cover (appearance, approximate)",0,d["fold_y"],d["fold_z"],a["cover_thickness"],d["fold_width"],d["fold_height"])
    box("Motor envelope (appearance, approximate)",d["envelope_x"],d["motor_y"]-a["motor_width"]/2,d["motor_z"]-a["motor_width"]/2,a["motor_length"],a["motor_width"],a["motor_width"])
    def bore(name, target, diameter, depth, base, axis="Z"):
        add("solid.cylinder", diameter=diameter, height=depth, base=base, axis=axis,
            operation="cut", targets=[target], name=name)
    plate="Motor interface (appearance, approximate)"
    thickness=a["cover_thickness"]
    span=d["motor_pcd"]+2*thickness
    box(plate,d["motor_x"],d["motor_y"]-span/2,d["motor_z"]-span/2,thickness,span,span)
    bore("Motor pilot",plate,d["motor_pilot"],thickness,[d["motor_x"],d["motor_y"],d["motor_z"]],"X")
    for i,(sy,sz) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        offset=d["motor_pcd"]/(2*math.sqrt(2))
        bore(f"Motor tapped bore {i}",plate,d["motor_thread"],thickness,
             [d["motor_x"],d["motor_y"]+offset*sy,d["motor_z"]+offset*sz],"X")
    slider="Slider (appearance, approximate)"
    for i,x in enumerate(table_x(d)):
        for j,y in enumerate((-d["hy"]/2,d["hy"]/2)):
            bore(f"Table tapped bore {i} {j}",slider,d["thread"],d["depth"],[d["origin"]+x,y,d["height"]-d["depth"]])
    if LAYOUT["has_table_dowels"]:
        for i,y in enumerate((-d["table_dowel_y"]/2,d["table_dowel_y"]/2)):
            bore(f"Table dowel {i}",slider,d["table_dowel_diameter"],d["table_dowel_depth"],[d["origin"]+(-d["table_dowel_pitch"]/2 if i==0 else d["table_dowel_pitch"]/2),y,d["height"]-d["table_dowel_depth"]])
    if LAYOUT["has_side_holes"]:
        for i,x in enumerate((-d["side_pitch"]/2,d["side_pitch"]/2)):
            for j,side in enumerate((-1,1)):
                bore(f"Side tapped bore {i} {j}",slider,d["side_diameter"],d["side_depth"],
                     [d["origin"]+x, -d["side_y"]/2 if side<0 else d["side_y"]/2-d["side_depth"],d["height"]-d["side_from_top"]],"Y")
    for j,y in enumerate(base_y(d)):
        seed=f"Base tapped seed {j}"
        bore(seed,"Body (appearance, approximate)",d["base_thread"],d["base_depth"],[d["base_first"],y,0])
        if not isinstance(d["base_intervals"], (int,float)) or d["base_intervals"]>0:
            add("solid.pattern.rectangular",features=[seed],dir1=[1,0,0],count1=d["base_pattern_count"],spacing1=d["base_pitch"],name=f"Base pattern {j}")
        if LAYOUT["base_end_holes"]:
            bore(f"Base end {j}","Body (appearance, approximate)",d["base_thread"],d["base_depth"],[d["base_end"],y,0])
    if LAYOUT["has_base_dowels"]:
        for i,key in enumerate(("base_dowel_first","base_dowel_second")):
            bore(f"Base dowel {i}","Body (appearance, approximate)",d["base_dowel_diameter"],d["base_dowel_depth"],
                 [d[key],0 if LAYOUT["centre_base_dowels"] else -d["base_y"]/2 if i==0 else d["base_y"]/2,0])
    add("component.metadata.set",component=s.code,part_number=s.code,description=s.description,material="Aluminum alloy")
    add("document.metadata.set",values={"part_number":s.code,"description":s.description})
    if d["mount"]=="BC" and isinstance(d["fold_width"],(int,float)):
        c=[cmd for cmd in c if cmd["params"].get("name")!="Folded cover (appearance, approximate)"]
    return c
def parse_build(code):
    s=parse(code); return s,commands(s)
