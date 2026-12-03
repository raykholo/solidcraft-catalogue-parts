"""Catalogue-driven built-in-guide actuator. X is travel, Y transverse, Z up."""
from pathlib import Path
from dataclasses import dataclass
import re,csv
DATA=Path(__file__).resolve().parents[1]/"data"
def rows(name):
    with (DATA/name).open() as f: return list(csv.DictReader(f))
TABLE={r["key"]:r for r in rows("sizes.csv")}
APPEARANCE={r["key"]:r for r in rows("appearance.csv")}
for key in TABLE: TABLE[key].update({k:v for k,v in APPEARANCE[key].items() if k not in ("source","page","status")})
OPTIONS=rows("options.csv")
TYPE=OPTIONS[0]["type"]
class CodeError(ValueError): pass
MESSAGE="Unsupported code or option; use a listed catalogue stroke, lead, motor position, brand/power and sensor combination; custom motors require installation dimensions."
@dataclass
class Robot:
    code:str
    d:dict
    @property
    def description(self): return "MISUMI "+self.code+"; guide built-in actuator; motor purchased separately. Cover thickness, internal profile and motor illustration (appearance, approximate)."
def parse(code):
    code=code.strip().upper()
    m=re.fullmatch(re.escape(TYPE)+r"-L(5|10|20)-(\d+)-(BC|BL|BR|BM)-([MPYTZH])(10|20|40)-([CD])",code)
    if not m: raise CodeError(MESSAGE)
    lead,stroke,pos,brand,power,sensor=m.groups()
    if not any(all(r[k]==v for k,v in zip(("lead","position","brand","power","sensor"),(lead,pos,brand,power,sensor))) for r in OPTIONS): raise CodeError(MESSAGE)
    r=TABLE.get(pos+"-"+stroke)
    if r is None: raise CodeError(MESSAGE)
    return Robot(code,{k:float(v) for k,v in r.items() if k not in ("key","source","page","status")})
def geometry(d=None):
    # The same expression stream builds the Python and parametric forms.
    c=[]
    def v(x):
        if d is None: return x
        if isinstance(x,str): return eval(x,{"__builtins__":{}},d)
        if isinstance(x,list): return [v(y) for y in x]
        return x
    def add(cmd,**p): c.append({"command":cmd,"params":p})
    def box(name,l,w,h,x,y,z):
        add("solid.box",length=v(l),width=v(w),height=v(h),corner=v([x,y,z]),name=name,body_name=name)
    def hole(name,target,diam,depth,x,y,z):
        add("solid.cylinder",diameter=v(diam),height=v(depth),base=v([x,y,z]),axis="Z",operation="cut",targets=[target],name=name)
    box("Body","L","W","base_h",0,"-W/2",0)
    box("Slider","table_l","table_w","H-base_h", "origin-table_l/2","-table_w/2","base_h")
    box("Cover (appearance, approximate)","L-head","cover_w","cover_t","head","-cover_w/2","base_h-cover_t")
    box("Motor mount envelope (appearance, approximate)","head","env_w","env_h",0,"env_y","env_z")
    for i in range(int(max(float(r["N"]) for r in TABLE.values())/2)-1):
        for sign in (-1,1):
            hole(f"Base hole {i} {sign}","Body","base_d","base_depth",f"head+{i}*pitch",f"{sign}*base_pitch/2",0)
    for sign in (-1,1):
        hole(f"Base end hole {sign}","Body","base_d","base_depth","head+M*pitch+A",f"{sign}*base_pitch/2",0)
    for i in range(int(max(float(r["table_count"]) for r in TABLE.values())/2)):
        for sign in (-1,1):
            hole(f"Table hole {i} {sign}","Slider","table_d","table_depth",f"origin+tx{i}",f"{sign}*table_pitch/2","H-table_depth")
    for i,sign in enumerate((-1,1)):
        hole(f"Slider dowel {i}","Slider","dowel","dowel_depth","origin",f"{sign}*table_pitch/2","H-dowel_depth")
        hole(f"Base dowel {i}","Body","base_dowel","base_dowel_depth",f"head+{i}*100",0,0)
    if d is not None:
        c=[x for x in c if not (x['params'].get('name','').startswith('Base hole') and int(x['params']['name'].split()[2])>=d['N']/2-1) and not (x['params'].get('name','').startswith('Table hole') and int(x['params']['name'].split()[2])>=d['table_count']/2)]
    return c

def commands(s):
    c=[{"command":"component.create","params":{"name":s.code}}]+geometry(s.d)
    c += [{"command":"component.metadata.set","params":{"component":s.code,"part_number":s.code,"description":s.description,"material":"Aluminum alloy; clear anodized"}},{"command":"document.metadata.set","params":{"values":{"part_number":s.code,"description":s.description}}}]
    return c

def parse_build(code):
    s=parse(code); return s,commands(s)
