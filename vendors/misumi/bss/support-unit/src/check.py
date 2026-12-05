"""Measure catalogue interfaces; appearance is excluded."""
from runtime.check import Rows, run_measure
from runtime.sc import slug

def check(s, sc, out):
    d=s.dims
    r=run_measure(sc,[{"command":"inspect.measure","params":{}},{"command":"model.faces","params":{"body":s.code}}],out,slug(s.code))
    m=r[0]; b=m["bodies"][0]; bb=b["bbox"]
    faces=r[1]["faces"] if isinstance(r[1],dict) else r[1][0]["faces"]
    R=Rows(); src=d["source"]+" "+d["page"]
    R.eq("one closed housing",1,m["body_count"] if b["closed"] else 0,src)
    for axis,key in ((0,"B"),(1,"H"),(2,"L")):
        R.num("housing envelope "+key,d[key],bb["max"][axis]-bb["min"][axis],0.005,src)
    cyl=[f["cylinder"] for f in faces if f.get("cylinder")]
    axis=2 if d["shape"]=="round" else 1
    holes=[c for c in cyl if abs(c["radius"]-d["d1"]/2)<0.005 and abs(abs(c["axis"][axis])-1)<0.005]
    expected=4 if d["shape"]=="round" or d["C1"] else 2
    R.eq("mounting through-hole count",expected,len(holes),src)
    if axis==1:
        R.true("mounting pitch P",all(abs(abs(c["origin"][0])-d["P"]/2)<0.005 for c in holes),src)
        if d["C1"]:
            R.true("mounting rows C1 and C2",all(min(abs(c["origin"][2]-z) for z in (d["C2"],d["C2"]+d["C1"]))<0.005 for c in holes),src)
    if d["V"]:
        R.true("bearing seat V and centre height",any(abs(c["radius"]-d["V"]/2)<0.005 and abs(abs(c["axis"][2])-1)<0.005 and abs(c["origin"][1]-(0 if axis==2 else d["h"]))<0.005 for c in cyl),src)
    if d["d2"]:
        cb=[c for c in cyl if abs(c["radius"]-d["d2"]/2)<0.005 and abs(abs(c["axis"][axis])-1)<0.005]
        R.eq("counterbore count",expected,len(cb),src)
    return R
