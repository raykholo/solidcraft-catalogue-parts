"""Measure nominal pulley and frame envelopes for every supported catalogue row."""
from runtime.check import Rows, run_measure
from runtime.sc import slug
def check(s, sc, out):
    m=run_measure(sc,[{"command":"inspect.measure","params":{}}],out,slug(s.code))[0]
    r=Rows()
    bodies={b["name"]:b for b in m["bodies"]}
    for name in ("Pulley 1","Pulley 2"):
        b=bodies[name];bb=b["bbox"]
        for axis,want,label in ((0,s.d["D"],"diameter X"),(1,s.d["B"],"belt width"),(2,s.d["D"],"diameter Z")):
            r.num(name+" "+label,want,bb["max"][axis]-bb["min"][axis],.005,"S1 "+str(s.d["page"]))
        r.true(name+" closed",b["closed"],"S1")
    for name in ("Frame -1","Frame 1"):
        bb=bodies[name]["bbox"]
        r.num(name+" length",s.d["L"],bb["max"][0]-bb["min"][0],.005,"S1")
        r.num(name+" height",s.d["frame_height"],bb["max"][2]-bb["min"][2],.005,"S1")
    r.num("pulley centre distance",s.d["L"],bodies["Pulley 2"]["bbox"]["min"][0]-bodies["Pulley 1"]["bbox"]["min"][0],.005,"S1")
    return r
