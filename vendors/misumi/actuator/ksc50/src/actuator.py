from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data"
ROWS = {r["code"]: {k: num(v) for k,v in r.items()} for r in read_csv(DATA / "dimensions.csv")}
ERROR = "unsupported ordering code, size, base length or option; use a listed catalogue configuration (KS: B1-F0 without sensors; KUA: table length 150 without alterations)"
@dataclass
class Actuator:
    code: str
    d: dict
    @property
    def description(self): return "MISUMI Economy single axis actuator " + self.code

def parse(code):
    key = code.strip().upper()
    if key not in ROWS: raise ValueError(ERROR)
    return Actuator(key, ROWS[key])

PARAMS = ["L","total","stroke","W","t","Wt","H","Lt","px","py","hd","depth","mx","pitch","dh","cb","cbd","end","motor_length","mh","G","o"]
def geometry(d, parameterized=False):
    d = dict(d, motor_length=d["ml"])
    c=[]
    def add(cmd,**p): c.append({"command":cmd,"params":p})
    def e(expr):
        return expr if parameterized else eval(expr, {"__builtins__":{}}, d)
    if parameterized:
        for k in PARAMS: add("parameters.add",name=k,expression=str(d[k]),unit="mm")
    add("component.create",name="Actuator")
    def box(name,x,y,z,w,l,h):
        add("sketch.create",plane={"origin":[e(x),e(y),e(z)],"x_dir":[1,0,0],"y_dir":[0,1,0]},name=name+" profile")
        add("sketch.line",points=[[0,0],[e(w),0],[e(w),e(l)],[0,e(l)]],closed=True)
        add("sketch.finish")
        add("solid.extrude",distance=e(h),name=name,body_name=name)
    # t is the published base envelope height, not the small section offset.
    # Internal relief and guide raceways remain appearance approximations.
    box("Base","-W/2","0","0","W","L+o","t")
    # Unlabelled rail cross-section and end-block outline are appearance only.
    for side in (-1,1):
        box(f"Rail {side} (appearance, approximate)",f"{side}*W/4-W/20","end","t","W/10","L-2*end","H-depth-t")
    box("Table","-Wt/2","o+L/2-Lt/2","H-depth","Wt","Lt","depth")
    box("End block (appearance, approximate)","-W/2","0","t","W","end","mh-t")
    box("Motor bracket envelope","-W/2","L+o","0","W","motor_length","mh")
    for i in range(int(d["n"])):
        for side in (-1,1):
            x=f"{side}*mx/2";y=f"o+G+{i}*pitch"
            add("solid.cylinder",diameter=e("dh"),height=e("t"),base=[e(x),e(y),0],axis="Z",operation="cut",targets=["Base"],name=f"Mount {i} {side}")
            add("solid.cylinder",diameter=e("cb"),height=e("cbd"),base=[e(x),e(y),e("t-cbd")],axis="Z",operation="cut",targets=["Base"],name=f"Counterbore {i} {side}")
    for a in (-1,1):
        for b in (-1,1):
            add("solid.cylinder",diameter=e("hd"),height=e("depth"),base=[e(f"{a}*py/2"),e(f"o+L/2+{b}*px/2"),e("H-depth")],axis="Z",operation="cut",targets=["Table"],name=f"Table nominal thread bore {a} {b}")
    return c

def commands(s):
    c=geometry(s.d)
    for cmd,p in [("component.metadata.set",dict(component="Actuator",part_number=s.code,description=s.description,material="Catalogue mixed materials")),("document.metadata.set",dict(values={"part_number":s.code,"description":s.description}))]:c.append({"command":cmd,"params":p})
    return c

def parse_build(code):
    s=parse(code);return s,commands(s)
