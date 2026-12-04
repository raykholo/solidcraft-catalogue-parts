"""Measure every catalogue interface; never dimension-check appearance choices."""
from runtime.check import Rows, run_measure, find_key
from runtime.table import num
from . import stage

TOL = .01

def faces(value):
    return value["faces"] if isinstance(value,dict) else value[0]["faces"]

def threads(value):
    if isinstance(value,dict): return value.get("threads",[])
    if isinstance(value,list):
        out=[]
        for item in value:
            if isinstance(item,dict): out.extend(item.get("threads",[]))
        return out
    return []

def check(s, sc, out):
    measured=run_measure(sc,[{"command":"inspect.measure","params":{}}],out,s.code+"-bounds")[0]
    bodies=measured["bodies"]
    # Use measured names, including any insertion namespace; never assume
    # inspector order or rename bodies in the checking adapter.
    expected=s.body_names
    R=Rows();src="S1 "+stage.INFO["page"]
    R.eq("body count",len(expected),len(bodies),src)
    R.true("all bodies closed",bool(bodies) and all(b["closed"] for b in bodies),src)
    if len(bodies)!=len(expected):return R
    byname={}
    for name in expected:
        matches=[b for b in bodies if b["name"].endswith(name)]
        R.eq("unique body named "+name,1,len(matches),src)
        if len(matches)!=1:return R
        byname[name]=matches[0]
    commands=[]
    for b in [byname[name] for name in expected]:
        commands += [{"command":"model.faces","params":{"body":b["name"]}},
                     {"command":"model.threads","params":{"body":b["name"]}}]
    commands += [{"command":"document.metadata","params":{}}]
    result=run_measure(sc,commands,out,s.code+"-interfaces")
    fs={name:faces(result[i*2]) for i,name in enumerate(expected)}
    th={name:threads(result[i*2+1]) for i,name in enumerate(expected)}
    d=s.d
    def eq(label,spec,got):R.num(label,spec,got,TOL,src)
    def extent(name,axis):
        bb=byname[name]["bbox"];return bb["max"][axis]-bb["min"][axis]
    def plane_at(name,axis,coord,centre):
        lateral=[i for i in range(3) if i!=axis]
        return any(f.get("plane_normal") and abs(abs(f["plane_normal"][axis])-1)<1e-6 and abs(f["centroid"][axis]-coord)<TOL and all(abs(f["centroid"][i]-x)<TOL for i,x in zip(lateral,centre)) for f in fs[name])
    def cylinders(name,diam,axis):
        return [f["cylinder"] for f in fs[name] if f.get("cylinder") and abs(f["cylinder"]["radius"]-diam/2)<TOL and abs(abs(f["cylinder"]["axis"][axis])-1)<1e-6]
    for body in ["Base","Table"]:eq(body+" width",d["width"],extent(body,0))
    if not s.vertical:
        for body in ["Base","Table"]:eq(body+" table-length datum",d["width"],extent(body,1))
        eq("body height",d["height"],byname["Table"]["bbox"]["max"][2]-byname["Base"]["bbox"]["min"][2])
        table_axis=2;u,v=0,1
        top=d["height"]
    else:
        table_axis=1;u,v=0,2;top=0
        eq("vertical table height",d["width"],extent("Table",2))
        eq("table lower edge above base",d["table_bottom"],byname["Table"]["bbox"]["min"][2])
        eq("carriage depth",d["stage_depth"],byname["Support (appearance, approximate)"]["bbox"]["max"][1]-byname["Table"]["bbox"]["min"][1])
        if any(r["code"]==s.base_code and r["name"]=="base_length" for r in stage.DIMENSIONS):
            eq("support overall depth",d["base_length"],extent("Base",1))
    # Compare each nominal thread's centre, direction, designation and axial
    # interval, rather than inferring a hole from a matching radius elsewhere.
    want=s.holes+([dict(x=0,y=0,thread=d["center_thread"],depth=d["center_depth"])] if d["center_thread"] else [])
    actual=th["Table"]
    R.eq("table thread count",len(want),len(actual),src)
    for i,h in enumerate(want):
        x,y,dep=h["x"],h["y"],h["depth"]
        if s.vertical:y+=d["table_bottom"]+d["width"]/2
        candidates=[t for t in actual if t["designation"].lower().replace("×","x").replace(" ","")==h["thread"].lower() and abs(t["axis_point"][u]-x)<TOL and abs(t["axis_point"][v]-y)<TOL and abs(abs(t["axis"][table_axis])-1)<1e-6]
        R.eq(f"thread {i}: {h['thread']} at {x:g},{y:g}",1,len(candidates),src)
        if candidates:
            t=candidates[0]
            eq(f"thread {i} depth",dep,abs(t["end"]-t["start"]))
            ends=[t["axis_point"][table_axis]+t["axis"][table_axis]*t[k] for k in ["start","end"]]
            eq(f"thread {i} mouth datum",top,min(ends) if s.vertical else max(ends))
    # Four base holes: diameter, count and both independent pitch coordinates.
    mount=cylinders("Base",d["hole"],2)
    R.eq("four base mounting cylinders",4,len(mount),src)
    if mount:
        xs=sorted({round(c["origin"][0],5) for c in mount});ys=sorted({round(c["origin"][1],5) for c in mount})
        R.eq("two mounting columns",2,len(xs),src);R.eq("two mounting rows",2,len(ys),src)
        eq("base X pitch",d["base_pitch_x"],xs[-1]-xs[0]);eq("base Y pitch",d["base_pitch_y"],ys[-1]-ys[0])
        R.true("base rectangular pattern",{(round(c['origin'][0],5),round(c['origin'][1],5)) for c in mount}=={(x,y) for x in xs for y in ys},src)
        eq("base pattern centred in X",0,(xs[-1]+xs[0])/2)
        if not s.vertical:eq("base pattern centred in Y",0,(ys[-1]+ys[0])/2)
        elif any(r["code"]==s.base_code and r["name"]=="base_hole_origin" for r in stage.DIMENSIONS):
            eq("base mounting row datum",d["base_hole_origin"],(ys[-1]+ys[0])/2)
    if d["counterbore"]:
        cb=cylinders("Base",d["counterbore"],2)
        R.eq("four counterbore cylinders",4,len(cb),src)
        R.true("counterbores coaxial with mount holes",len(cb)==4 and {(round(c['origin'][0],5),round(c['origin'][1],5)) for c in cb}=={(round(c['origin'][0],5),round(c['origin'][1],5)) for c in mount},src)
        base_top=byname["Base"]["bbox"]["max"][2]
        for i,c in enumerate(cb):
            centre=[c["origin"][0],c["origin"][1]]
            R.true(f"counterbore {i} depth from foot face",plane_at("Base",2,base_top-d["cb_depth"],centre),src)
    else:R.eq("no unspecified counterbores",4,len([f for f in fs["Base"] if f.get("cylinder")] ),src)
    # Centre locating holes: both blind bottoms are separate measured planes.
    if d["dowel_diameter"]:
        cyl=cylinders("Table",d["dowel_diameter"],table_axis)
        centre_v=d["table_bottom"]+d["width"]/2 if s.vertical else 0
        centre=[c for c in cyl if abs(c["origin"][u])<TOL and abs(c["origin"][v]-centre_v)<TOL]
        R.eq("front locating-hole diameter and centre",1,len(centre),src)
        bottom=d["dowel_depth"] if s.vertical else d["height"]-d["dowel_depth"]
        R.true("front locating-hole depth",plane_at("Table",table_axis,bottom,[0,centre_v]),src)
        if d["back_dowel_depth"]:
            back=cylinders("Base",d["dowel_diameter"],2)
            R.eq("back locating-hole diameter and centre",1,len([c for c in back if abs(c["origin"][0])<TOL and abs(c["origin"][1])<TOL]),src)
            R.true("back locating-hole depth",plane_at("Base",2,d["back_dowel_depth"],[0,0]),src)
    # Only default-code published envelope datums are checked. Alteration shapes
    # have no dimensioned envelope; approximate tool lengths are never checked.
    if s.option=="default":
        clamp=byname["Clamp (appearance, approximate)"]
        eq("clamp projection",d["clamp_extension"],clamp["bbox"]["max"][0]-d["width"]/2)
        R.true("clamp shaft diameter",bool(cylinders("Clamp (appearance, approximate)",d["clamp_diameter"],0)),src)
        feed=byname["Feed 1 (appearance, approximate)"]
        if s.vertical:
            eq("feed projection above table",d["feed_extension"],feed["bbox"]["max"][2]-(d["table_bottom"]+d["width"]))
            R.true("feed barrel diameter",bool(cylinders("Feed 1 (appearance, approximate)",d["feed_diameter"],2)),src)
        else:
            eq("left-side projection",d["feed_left"],-d["width"]/2-feed["bbox"]["min"][0])
            if any(r["code"]==s.base_code and r["name"]=="feed_tail" for r in stage.DIMENSIONS):
                eq("lower-side feed projection",d["feed_tail"],-d["width"]/2-feed["bbox"]["min"][1])
            R.true("feed barrel diameter",bool(cylinders("Feed 1 (appearance, approximate)",d["feed_diameter"],1)),src)
            for key,axis in [("overall_x",0),("overall_y",1)]:
                if any(r["code"]==s.base_code and r["name"]==key for r in stage.DIMENSIONS):
                    eq(key,d[key],max(b["bbox"]["max"][axis] for b in bodies)-min(b["bbox"]["min"][axis] for b in bodies))
    R.eq("part-number metadata",s.code,find_key(result[-1],"part_number"),"metadata")
    return R
