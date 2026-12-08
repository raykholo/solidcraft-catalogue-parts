"""Measure published dimensions; never certify approximate cross sections."""
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug

def check(s,sc,out):
    names=[s.code,"Cover","Slider"]
    cmds=[{"command":"inspect.measure","params":{}}]+[{"command":"model.faces","params":{"body":n}} for n in names]
    cmds += [{"command":"document.metadata","params":{}}]
    res=run_measure(sc,cmds,out,slug(s.code)); R=Rows(); d=s.d
    bodies={b["name"]:b for b in res[0]["bodies"]}
    bodies[s.code]=res[0]["bodies"][0]
    for name,width,length in [(s.code,d["bw"],d["L"]),("Cover",d["cw"],d["L"]),("Slider",d["sw"],d["sl"])]:
        bb=bodies[name]["bbox"]
        R.num(name+" length",length,bb["max"][0]-bb["min"][0],0.005,"S1 "+str(d["page"]))
        R.num(name+" width",width,bb["max"][1]-bb["min"][1],0.005,"S1 "+str(d["page"]))
    R.num("slider top height",d["H"],bodies["Slider"]["bbox"]["max"][2],0.005,"S1")
    def cyl(result,diam):
        fs=result["faces"] if isinstance(result,dict) else result[0]["faces"]
        return [f["cylinder"] for f in fs if f.get("cylinder") and abs(f["cylinder"]["radius"]-diam/2)<0.001]
    for diam,label in [(d["hd"],"through"),(d["cbd"],"counterbore")]:
        cs=cyl(res[1],diam)
        want={(round((d["L"]-d["P"]*d["pitch"])/2+i*d["pitch"],3),round(sign*float(y)/2,3)) for i in range(d["P"]+1) for y in str(d["my"]).split("|") for sign in (-1,1)}
        got={(round(c["origin"][0],3),round(c["origin"][1],3)) for c in cs}
        R.true(label+" diameter and complete hole positions (N, P, pitch)",got==want,"S1")
    for diam,key,label in [(d["thread"],"hx","nominal threaded holes"),(d["dd"],"hx","H7 dowels")]:
        cs=cyl(res[3],diam)
        spans=str(d[key]).split("|") if label=="nominal threaded holes" else ["0"]
        want={(round(d["L"]/2+sign*float(x)/2,3),round(side*d["hy"]/2,3)) for x in spans for sign in (-1,1) for side in (-1,1)}
        got={(round(c["origin"][0],3),round(c["origin"][1],3)) for c in cs}
        R.true(label+" diameter and positions",want.issubset(got),"S1")
    def plane_z(result):
        fs=result["faces"] if isinstance(result,dict) else result[0]["faces"]
        return [f["centroid"][2] for f in fs if f.get("plane_normal") and abs(abs(f["plane_normal"][2])-1)<0.001]
    for label,want,zs in [("backside counterbore depth",d["cbdepth"],plane_z(res[1])),("thread depth",d["H"]-d["tdepth"],plane_z(res[3])),("dowel depth",d["H"]-d["ddepth"],plane_z(res[3]))]:
        R.true(label,any(abs(z-want)<0.005 for z in zs),"S1")
    R.eq("ordering metadata",s.code,find_key(res[-1],"part_number"),"-")
    return R
