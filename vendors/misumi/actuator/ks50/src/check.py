from runtime.check import Rows, run_measure
from runtime.sc import slug

def check(s, sc, out):
    names=["Base","Table","Motor bracket envelope"]
    cmds=[{"command":"inspect.measure","params":{}}]+[{"command":"model.faces","params":{"body":n}} for n in names[:2]]
    r=run_measure(sc,cmds,out,slug(s.code)); R=Rows();d=s.d
    bodies={b["name"]:b for b in r[0]["bodies"]}
    for name, dims in [("Base",[d["W"],d["L"]+d["o"],d["t"]]),("Table",[d["Wt"],d["Lt"],d["depth"]]),("Motor bracket envelope",[d["W"],d["motor_length"],d["mh"]])]:
        bb=bodies[name]["bbox"]
        for axis,want in enumerate(dims):R.num(f"{name} extent {axis}",want,bb["max"][axis]-bb["min"][axis],0.005,"S1 p."+str(d["page"]))
    R.num("table top height H",d["H"],bodies["Table"]["bbox"]["max"][2],0.005,"S1")
    for reply,diameter,want,label in [(r[1],d["dh"],2*d["n"],"base mounting holes"),(r[2],d["hd"],4,"table nominal thread bores")]:
        faces=reply["faces"] if isinstance(reply,dict) else reply[0]["faces"]
        cylinders=[f["cylinder"] for f in faces if f.get("cylinder") and abs(f["cylinder"]["radius"]-diameter/2)<0.005]
        R.eq(label,want,len(cylinders),"S1")
    # A through bore must survive below each counterbore; do not weaken the
    # diameter/count assertion above when changing the base section.
    R.eq("counterbore leaves through bore", True, d["t"] > d["cbd"], "S1")
    faces=r[1]["faces"] if isinstance(r[1],dict) else r[1][0]["faces"]
    counterbores=[f["cylinder"] for f in faces if f.get("cylinder") and abs(f["cylinder"]["radius"]-d["cb"]/2)<0.005]
    R.eq("base counterbores", 2*d["n"], len(counterbores), "S1")
    return R
