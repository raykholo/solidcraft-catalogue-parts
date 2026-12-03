"""Build one saved model with topology suppression per catalogue example."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit as pk
GEN=next(g for g in registry.generators() if g.dir.resolve()==HERE.parent.resolve())
mod=GEN.module("conveyor")
PKG=HERE/"package"
def cells(d):
    values={k:f"{v} mm" for k,v in mod.values(d).items()}
    # Keep placement dependent on the editable envelope, including reversed drives.
    centre="L / 2" if d["drive_x"]==d["L"]/2 else f"{d['drive_x']} mm"
    values["motor_x"]=centre+" - motor_length / 2"
    values["motor_y"]="-B / 2 - motor_span" if d["reverse"] else "B / 2"
    return values

def rules(ids):
    def rule(key,condition,effect):
        return {"id":key,"name":key,"condition":condition,"effect":effect}
    def pc(name,op,value):
        return {"type":"parameter","parameter":name,"operator":op,"expression":value}
    out=[rule("catalogue-widths",{"type":"always"},
              {"type":"allow_parameter_values","parameter":"B",
               "expressions":[f"{b} mm" for b in mod.RANGES]})]
    for b,r in mod.RANGES.items():
        out.append(rule(f"length-for-width-{b}",pc("B","eq",f"{b} mm"),
                        {"type":"parameter_range","parameter":"L",
                         "minimum":f"{r['L_min']} mm","maximum":f"{r['L_max']} mm"}))
    # Each allowed-value effect is limited to 128 entries. Partition the
    # continuous range into adjacent half-open intervals so fractional lengths
    # and values between catalogue steps cannot fall through an uncovered gap.
    for b,r in mod.RANGES.items():
        step=int(r["L_step"])
        start=((int(r["L_min"])+step-1)//step)*step
        lengths=list(range(start,int(r["L_max"])+1,step))
        for offset in range(0,len(lengths),128):
            chunk=lengths[offset:offset+128]
            terms=[pc("B","eq",f"{b} mm")]
            if offset: terms.append(pc("L","ge",f"{chunk[0]} mm"))
            if offset+128<len(lengths):
                terms.append(pc("L","lt",f"{lengths[offset+128]} mm"))
            out.append(rule(f"length-steps-{b}-{offset}",
                            {"type":"all","conditions":terms},
                            {"type":"allow_parameter_values","parameter":"L",
                             "expressions":[f"{x} mm" for x in chunk]}))
    return out

def build():
    data=[(r["key"], {k:mod.num(v) for k,v in r.items()}) for r in mod.read_csv(PKG/"tables/configurations.csv")]
    first=dict(data[0][1]); first["belt"]="H9"; first["motor"]="G"
    # Include the union of optional features, so no later row loses a body.
    shape=mod.geometry(first)
    names={c["params"].get("name") for c in shape}
    for _,d in data:
        for command in mod.geometry(d):
            if command["command"].startswith("solid.") and command["params"]["name"] not in names:
                shape.append(command); names.add(command["params"]["name"])
    features=[c["params"]["name"] for c in shape if c["command"].startswith("solid.")]
    v=cells(first)
    cmds=[{"command":"parameters.add","params":{"name":k,"expression":x,"unit":"mm"}} for k,x in v.items()]+shape
    rows=[]
    for code,d in data:
        present={c["params"]["name"] for c in mod.geometry(d) if c["command"].startswith("solid.")}
        vals={"param:"+k:x for k,x in cells(d).items()}
        vals.update({"suppress:"+name:name not in present for name in features})
        rows.append((code,vals))
    pk.build_model(PKG,"conveyor.sc",cmds,list(v),features,rows,rules,data[0][0])
if __name__=="__main__":build()
