"""Catalogue example configurations; all dimensions are loaded from cited CSV rows."""
from pathlib import Path
from dataclasses import dataclass
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data/configurations.csv"
ROWS = {r["key"]: {k: num(v) for k, v in r.items()} for r in read_csv(DATA)}
class CodeError(ValueError): pass
@dataclass
class Conveyor:
    code: str
    d: dict
    @property
    def description(self): return "MISUMI Economy flat belt conveyor " + self.code + "; simplified frame, belt and motor (appearance, approximate)"
RANGES = {int(r["B"]): {k:num(v) for k,v in r.items()} for r in read_csv(DATA.parent / "ranges.csv")}
def parse(code):
    code = code.strip().upper()
    parts=code.split("-")
    if len(parts)<4:
        raise CodeError("Unsupported ordering configuration: incomplete ordering code")
    try: width,length=int(parts[2]),int(parts[3])
    except ValueError: raise CodeError("B and L must be catalogue integer dimensions")
    prototype=next((r for key,r in ROWS.items() if key.split("-")[:2]==parts[:2] and key.split("-")[5:]==parts[5:]),None)
    if prototype is None:
        raise CodeError("Unsupported ordering configuration: motor, belt and alteration choices must match a catalogue example in codes.txt")
    allowed=RANGES.get(width)
    if not allowed or length<allowed["L_min"] or length>allowed["L_max"] or length%allowed["L_step"]:
        raise CodeError("Unsupported B/L combination: consult the catalogue width versus pulley centre distance table")
    try: ribs=int(parts[4])
    except (ValueError, IndexError): raise CodeError("Number of ribs must be a positive integer")
    if ribs < 1:
        raise CodeError("Number of ribs must be a positive integer")
    d=dict(prototype); d.update(B=width,L=length,ribs=ribs,key=code)
    if d["drive_x"]==prototype["L"]/2: d["drive_x"]=length/2
    if d["light_length"] and d["light_start"]+d["light_length"]>length:
        raise CodeError("L cannot contain the specified luminous area")
    if d["ribs"] and d["ribs"]>(2*length+160)/50:
        raise CodeError("Number of ribs exceeds the catalogue limit (2L+160)/50")
    return Conveyor(code,d)
def geometry(d):
    """Same expression-based native recipe in Python and the saved parametric design."""
    c=[]
    def add(command, **params): c.append(dict(command=command, params=params))
    def box(name,l,w,h,x,y,z):
        add("solid.box", length=l,width=w,height=h,corner=[x,y,z],name=name,body_name=name)
    add("component.create",name="Conveyor")
    for side in (-1,1):
        y = "B / 2" if side==1 else "-B / 2 - rail"
        box("Frame " + str(side),"L","rail","frame_height",0,y,"-frame_height / 2")
    for i,x in enumerate((0,"L")):
        add("solid.cylinder",diameter="D",height="B",base=[x,"-B / 2",0],axis="Y",name="Pulley "+str(i+1),body_name="Pulley "+str(i+1))
    if d["belt"] != "J":
        for label,z in (("Upper belt (appearance, approximate)","D / 2"),("Return belt (appearance, approximate)","-D / 2 - thickness")):
            box(label,"L","B","thickness",0,"-B / 2",z)
    if d["motor"] != "R":
        box("Motor (appearance, approximate)","motor_length","motor_span","motor_height","motor_x","motor_y","-depth + D / 2 + thickness")
    if d["light_length"]:
        box("Light panel (appearance, approximate)","light_length","B","appearance_thickness","light_start","-B / 2","-appearance_thickness")
    if d["ribs"] and d["belt"] != "J":
        for i in range(max(1,int(d["ribs"])//2)):
            box("Rib "+str(i+1)+" (appearance, approximate)","appearance_thickness","B","rib_height",f"L * {i+1} / (rib_count + 1)","-B / 2","D / 2 + thickness")
    return c
def values(d):
    v={k:float(d[k]) for k in ("B","L","D","frame_height","motor_length","depth","thickness","rib_height","light_start","light_length")}
    # Unspecified details are appearance only, never checked as catalogue dimensions.
    v.update(rib_count=max(1,int(d["ribs"])//2),rail=max(float(d["width_add"])/2,5),motor_span=60,motor_height=max(float(d["depth"])-float(d["D"]),10),motor_x=float(d["drive_x"])-float(d["motor_length"])/2,motor_y=float(d["B"])/2,appearance_thickness=2)
    if d["reverse"]:v["motor_y"]=-float(d["B"])/2-v["motor_span"]
    return v
def commands(s):
    v=values(s.d)
    v["mm"]=1  # Evaluate the native unit expression in millimetres.
    def subst(x):
        if isinstance(x,list):return [subst(a) for a in x]
        if isinstance(x,dict):return {k:subst(a) for k,a in x.items()}
        if isinstance(x,str) and all(t in v for t in __import__('re').findall(r'[A-Za-z_]+',x)):
            try:return eval(x,{"__builtins__":{}},v)
            except (SyntaxError,NameError):pass
        return x
    return [dict(command=c["command"],params={k:subst(x) if k in ("length","width","height","corner","diameter","base") else x for k,x in c["params"].items()}) for c in geometry(s.d)]
def parse_build(code):
    s=parse(code);return s,commands(s)
