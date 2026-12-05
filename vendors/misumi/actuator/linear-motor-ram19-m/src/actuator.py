"""Catalogue tables and native command construction; envelope details are approximate."""
from pathlib import Path
from dataclasses import dataclass
import re
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data"
def rows(name): return [{k:num(v) for k,v in r.items()} for r in read_csv(DATA/name)]
D = rows("dimensions.csv")[0]
A = rows("appearance.csv")[0]
OPTIONS = rows("options.csv")[0]
STROKES = {int(r["stroke"]):r for r in rows("strokes.csv")}
class CodeError(ValueError): pass
ERROR = "Unsupported ordering code: select a catalogue stroke, driver and cable; B2/B3/B4 and series without body drawings are unsupported"
@dataclass
class Actuator:
    code: str
    d: dict
    @property
    def description(self): return "MISUMI linear motor actuator " + self.code + "; cross sections and cable exit (appearance, approximate)"
def parse(code):
    code=code.strip().upper()
    for typ in OPTIONS["types"].split("|"):
        prefix=typ+"-"
        if code.startswith(prefix):
            fields=code[len(prefix):].split("-")
            if len(fields)==3 and fields[0].isdigit():
                y,driver,cable=fields
                if int(y) in STROKES and y==str(int(y)) and driver in OPTIONS["drivers"].split("|") and cable in OPTIONS["cables"].split("|"):
                    return Actuator(code,{**D,**A,**STROKES[int(y)]})
    raise CodeError(ERROR)
def geometry(d, body, symbolic=False):
    c=[]
    def add(cmd,**kw): c.append({"command":cmd,"params":kw})
    def e(expr): return expr if symbolic else eval(expr,{"__builtins__":{}},d)
    def box(name,x0,x1,y0,y1,z0,z1,bname):
        add("sketch.create",name=name+" sketch",plane={"origin":[0,0,e(z0)],"x_dir":[1,0,0],"y_dir":[0,1,0]})
        add("sketch.line",points=[[e(x0),e(y0)],[e(x1),e(y0)],[e(x1),e(y1)],[e(x0),e(y1)]],closed=True)
        add("sketch.finish")
        add("solid.extrude",distance=e(f"({z1})-({z0})"),name=name,body_name=bname)
        add("browser.visibility",items=[name+" sketch"],visible=False)
    box("Base (appearance, approximate)","0","L","-bw/2","bw/2","0","H-sh",body)
    box("Cover (appearance, approximate)","0","L","-cw/2","cw/2","H-gap-ct","H-gap","Cover")
    # U cross-section keeps the slider clear of the cover.
    add("sketch.create",name="Slider sketch",plane={"origin":[e("L/2-sl/2"),0,0],"x_dir":[0,1,0],"y_dir":[0,0,1]})
    pts=[("-sw/2","H-sh"),("sw/2","H-sh"),("sw/2","H"),("cw/2+gap","H"),("cw/2+gap","H-sh/2"),("-cw/2-gap","H-sh/2"),("-cw/2-gap","H"),("-sw/2","H")]
    add("sketch.line",points=[[e(y),e(z)] for y,z in pts],closed=True)
    add("sketch.finish")
    add("solid.extrude",distance=e("sl"),name="Slider (appearance, approximate)",body_name="Slider")
    add("browser.visibility",items=["Slider sketch"],visible=False)
    for i in range(int(d["P"])+1):
        for j,spacing in enumerate(str(d["my"]).split("|")):
            for sign in (-1,1):
                x=f"(L-P*pitch)/2+{i}*pitch"; y=f"{sign}*{spacing}/2"
                for suffix,diam,depth in [("through","hd","H-sh"),("counterbore","cbd","cbdepth")]:
                    add("solid.cylinder",name=f"Mount {i} {j} {sign} {suffix}",diameter=e(diam),height=e(depth),base=[e(x),e(y),0],axis="Z",operation="cut",targets=[body])
    for i,spacing in enumerate(str(d["hx"]).split("|")):
        for sign in (-1,1):
            for side in (-1,1):
                add("solid.cylinder",name=f"Slider thread {i} {sign} {side}",diameter=e("thread"),height=e("tdepth"),base=[e(f"L/2+{sign}*{spacing}/2"),e(f"{side}*hy/2"),e("H-tdepth")],axis="Z",operation="cut",targets=["Slider"])
    for sign in (-1,1):
        add("solid.cylinder",name=f"Slider dowel {sign}",diameter=e("dd"),height=e("ddepth"),base=[e("L/2"),e(f"{sign}*hy/2"),e("H-ddepth")],axis="Z",operation="cut",targets=["Slider"])
    box("Cable exit (appearance, approximate)","L/2-gap","L/2+gap","sw/2","sw/2+gap","H-sh","H-sh+gap","Cable exit (appearance, approximate)")
    return c

def commands(s):
    return [{"command":"component.create","params":{"name":s.code}}]+geometry(s.d,s.code)+[
        {"command":"component.metadata.set","params":{"component":s.code,"part_number":s.code,"description":s.description,"material":"Aluminum alloy; clear anodized"}},
        {"command":"document.metadata.set","params":{"values":{"part_number":s.code,"description":s.description}}}]
def parse_build(code):
    s=parse(code)
    return s,commands(s)
