"""Measure catalogue envelopes and each nominal mounting bore independently."""
from runtime.check import Rows, run_measure, hole_cylinders
from runtime.sc import slug

def check(s, sc, out):
    names=["Body (appearance, approximate)","Slider (appearance, approximate)","Motor interface (appearance, approximate)"]
    result=run_measure(sc,[{"command":"inspect.measure","params":{}}]+[
        {"command":"model.faces","params":{"body":n}} for n in names],out,slug(s.code))
    bodies={b["name"]:b for b in result[0]["bodies"]}
    R=Rows();d=s.d;citation=d["source"]+" p."+str(d["page"])
    body=bodies[names[0]]["bbox"];slider=bodies[names[1]]["bbox"]
    for key,got in [("length",body["max"][0]-body["min"][0]),("width",body["max"][1]-body["min"][1]),("table_length",slider["max"][0]-slider["min"][0]),("table_width",slider["max"][1]-slider["min"][1]),("origin",(slider["max"][0]+slider["min"][0])/2),("height",slider["max"][2]-body["min"][2])]:
        R.num(key,d[key],got,0.005,citation)
    def faces(index):
        value=result[index]
        return value["faces"] if isinstance(value,dict) else value[0]["faces"]
    bf,sf=faces(1),faces(2)
    def bore(label,fs,axis,position,diameter,floor):
        transverse=[i for i in range(3) if i!=axis]
        cylinders=[c for c in hole_cylinders(fs) if abs(abs(c["axis"][axis])-1)<1e-6 and all(abs(c["origin"][i]-position[i])<0.005 for i in transverse)]
        R.eq(label+" count",1,len(cylinders),citation)
        R.num(label+" diameter",diameter,2*cylinders[0]["radius"] if len(cylinders)==1 else -1,0.005,citation)
        for i in transverse:
            R.num(label+" position "+str(i),position[i],cylinders[0]["origin"][i] if len(cylinders)==1 else -1,0.005,citation)
        floors=[f for f in fs if f.get("plane_normal") and abs(abs(f["plane_normal"][axis])-1)<1e-6 and all(abs(f["centroid"][i]-position[i])<0.005 for i in transverse)]
        R.true(label+" depth",any(abs(f["centroid"][axis]-floor)<0.005 for f in floors),citation)
    xs=[-d["hx"]/2,d["hx"]/2]
    if d["inner_hx"]:xs += [-d["inner_hx"]/2,d["inner_hx"]/2]
    for i,x in enumerate(xs):
        for j,y in enumerate((-d["hy"]/2,d["hy"]/2)):
            bore(f"table tapped {i}/{j}",sf,2,[d["origin"]+x,y,0],d["thread"],d["height"]-d["depth"])
    if "table_dowel_diameter" in d:
        for i,y in enumerate((-d["table_dowel_y"]/2,d["table_dowel_y"]/2)):
            bore(f"table dowel {i}",sf,2,[d["origin"]+(-d["table_dowel_pitch"]/2 if i==0 else d["table_dowel_pitch"]/2),y,0],d["table_dowel_diameter"],d["height"]-d["table_dowel_depth"])
    if d["side_pitch"]:
        for i,x in enumerate((-d["side_pitch"]/2,d["side_pitch"]/2)):
            for j,side in enumerate((-1,1)):
                bore(f"side tapped {i}/{j}",sf,1,[d["origin"]+x,0,d["height"]-d["side_from_top"]],d["side_diameter"],side*(d["side_y"]/2-d["side_depth"]))
    ys=(0,) if d["base_y"]==0 else (-d["base_y"]/2,d["base_y"]/2)
    xs=[d["base_first"]+i*d["base_pitch"] for i in range(int(d["base_intervals"])+1)]
    if "base_dowel_diameter" in d:xs.append(d["base_end"])
    R.eq("base hole count",d["base_count"],len(xs)*len(ys),citation)
    for i,x in enumerate(xs):
        for j,y in enumerate(ys):bore(f"base tapped {i}/{j}",bf,2,[x,y,0],d["base_thread"],d["base_depth"])
    if "base_dowel_diameter" in d:
        for i,key in enumerate(("base_dowel_first","base_dowel_second")):
            y=0 if d["base_thread"]==10 else (-d["base_y"]/2 if i==0 else d["base_y"]/2)
            bore(f"base dowel {i}",bf,2,[d[key],y,0],d["base_dowel_diameter"],d["base_dowel_depth"])
    motor=faces(3)
    citation="S3 p."+d["motor_page"]
    cylinders=[c for c in hole_cylinders(motor) if abs(abs(c["axis"][0])-1)<1e-6]
    pilot=[c for c in cylinders if abs(c["origin"][1]-d["motor_y"])<0.005 and abs(c["origin"][2]-d["motor_z"])<0.005]
    R.eq("motor pilot count",1,len(pilot),citation)
    R.num("motor pilot diameter",d["motor_pilot"],2*pilot[0]["radius"] if len(pilot)==1 else -1,0.005,citation)
    bolts=[c for c in cylinders if c not in pilot]
    R.eq("motor tapped count",4,len(bolts),citation)
    for i,c in enumerate(bolts):
        R.num(f"motor tapped diameter {i}",d["motor_thread"],2*c["radius"],0.005,citation)
        R.num(f"motor bolt circle {i}",d["motor_pcd"],2*((c["origin"][1]-d["motor_y"])**2+(c["origin"][2]-d["motor_z"])**2)**0.5,0.005,citation)
    if d["mount"]!="BC":
        citation="S4 p."+str(d["page"])
        cover=bodies["Folded cover (appearance, approximate)"]["bbox"]
        for label,expected,got in [
            ("folded width",d["fold_width"],cover["max"][1]-cover["min"][1]),
            ("folded height",d["fold_height"],cover["max"][2]-cover["min"][2]),
            ("folded lateral placement",d["fold_y"],cover["min"][1]),
            ("folded vertical placement",d["fold_z"],cover["min"][2])]:
            R.num(label,expected,got,0.005,citation)
    return R
