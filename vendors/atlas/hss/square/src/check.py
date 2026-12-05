"""Strict checks against each cited row; section properties remain data outputs."""
from runtime.check import Rows, run_measure
from runtime.sc import slug

def check(s, sc, out):
    src=s.row["source"]+" "+s.row["page"]
    B=s.code; L=s.length; w=s.w; h=s.h; t=s.t
    # Mid-side probes avoid the corners. For a round these points lie on radial walls.
    pt1=[L/2,w/2,0];pt2=[L/2,w/2-t,0]
    cmds=[{"command":"inspect.measure","params":{}},
          {"command":"inspect.measure","params":{"items":[{"type":"face","body":B,"point":pt1},{"type":"face","body":B,"point":pt2}]}}]
    m,wall=run_measure(sc,cmds,out,slug(B))
    R=Rows(); R.eq("one body",1,m["body_count"],src)
    b=m["bodies"][0]; bb=b["bbox"]
    R.true("closed",b["closed"],src)
    for i,(name,v) in enumerate([("length",L),("outside width / OD",w),("outside height / OD",h)]):
        R.num(name,v,bb["max"][i]-bb["min"][i],0.005,"free length input" if i==0 else src)
    R.num("measured design wall",t,wall["distance_mm"],0.005,src)
    return R
