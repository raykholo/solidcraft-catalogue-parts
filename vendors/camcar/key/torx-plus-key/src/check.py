"""Measure each selected catalogue row; appearance is never dimension checked."""
from runtime.check import Rows, run_measure
from runtime.sc import slug
from .key import TORX

def check(s, sc, out):
    m=run_measure(sc,[{"command":"inspect.measure","params":{}}],out,slug(s.code))[0]
    r=Rows(); cite=f"{s.source} p.{s.page} dimensional table"
    r.eq("one closed body",1,m["body_count"],cite)
    b=m["bodies"][0];r.true("closed solid",b["closed"],cite)
    bb=b["bbox"];extent=[bb["max"][i]-bb["min"][i] for i in range(3)]
    if s.bit:
        if not TORX:r.num("hex across flats",s.w,extent[1],0.005,cite)
    elif not TORX:
        r.num("overall short arm B",s.arm,extent[1],0.005,cite)
        r.num("overall long arm C",s.length,extent[2],0.005,cite)
        r.num("hex across corners (derived regular profile)",2*s.w/3**0.5,extent[0],0.005,cite)
    # The TORX PLUS curve and sharp elbow are appearance, not gauge-certified dimensions.
    return r
