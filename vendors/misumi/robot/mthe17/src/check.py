"""Measure only published envelope dimensions; never check appearance dimensions."""
from runtime.check import Rows, run_measure, hole_cylinders
from runtime.sc import slug
def check(s, sc, out):
    r=run_measure(sc,[{"command":"inspect.measure","params":{}}, {"command":"model.faces","params":{"body":"Slider (appearance, approximate)"}}],out,slug(s.code))
    bodies={b["name"]:b for b in r[0]["bodies"]}
    R=Rows()
    body=bodies["Body (appearance, approximate)"]["bbox"]
    slider=bodies["Slider (appearance, approximate)"]["bbox"]
    for name,want,got in [("body length",s.d["length"],body["max"][0]-body["min"][0]),("body width",s.d["width"],body["max"][1]-body["min"][1]),("table length",s.d["table_length"],slider["max"][0]-slider["min"][0]),("table origin",s.d["origin"],(slider["max"][0]+slider["min"][0])/2),("overall height",s.d["height"],slider["max"][2]-body["min"][2])]:
        R.num(name,want,got,0.005,"S1 p."+str(s.d["page"]))
    faces = r[1]["faces"] if isinstance(r[1], dict) else r[1][0]["faces"]
    cylinders = [c for c in hole_cylinders(faces) if abs(abs(c["axis"][2])-1) < 1e-6]
    want = {(round(s.d["origin"]+x, 3), round(y, 3)) for x in (-s.d["hx"]/2, s.d["hx"]/2) for y in (-s.d["hy"]/2, s.d["hy"]/2)}
    # Dowels can share the tapped diameter; select only the four table positions.
    nominal = [c for c in cylinders
               if abs(c["radius"]*2-s.d["thread"]) < 0.005
               and (round(c["origin"][0], 3), round(c["origin"][1], 3)) in want]
    pos = {(round(c["origin"][0],3), round(c["origin"][1],3)) for c in nominal}
    citation = "S1 p."+str(s.d["page"])
    R.eq("four nominal table bores", 4, len(nominal), citation)
    R.true("table bore pitches and origin", pos == want, citation)
    # Blind-bore floors are planar faces at the printed depth below the top.
    floors = [f for f in faces if f.get("plane_normal") and abs(abs(f["plane_normal"][2])-1)<1e-6 and abs(f["centroid"][2]-(s.d["height"]-s.d["depth"]))<0.005]
    R.eq("four table bore floors at published depth", 4, len(floors), citation)
    return R
