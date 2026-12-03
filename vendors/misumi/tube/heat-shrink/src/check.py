"""Measure each cited size at the unshrunk nominal dimensions."""
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug

def check(p, sc, out):
    r = p.row
    result = run_measure(sc, [
        {"command": "inspect.measure", "params": {}},
        {"command": "model.faces", "params": {"body": p.code}},
        {"command": "document.metadata", "params": {}},
    ], out, slug(p.code))
    m = result[0]
    b = m["bodies"][0]
    bb = b["bbox"]
    faces = result[1]["faces"] if isinstance(result[1], dict) else result[1][0]["faces"]
    groups = cyl_groups(faces)
    R = Rows()
    cite = str(r["source"]) + " " + str(r["page"])
    R.eq("one closed body", 1, m["body_count"] if b["closed"] else 0, cite)
    R.num("total length L", (p.length_mm if "family" in r else r["L"]), bb["max"][0]-bb["min"][0], 0.005, cite)
    od = r["D"] + 2*r["T"]
    for axis in (1, 2):
        R.num("outside diameter D+2T", od, bb["max"][axis]-bb["min"][axis], 0.005, cite)
    R.true("unshrunk bore D", round(r["D"]/2, 3) in groups, cite)
    R.true("unshrunk outside cylinder D+2T", round(od/2, 3) in groups, cite)
    planes = [f for f in faces if f.get("plane_normal") and abs(abs(f["plane_normal"][0])-1) < 1e-6]
    if "family" not in r:
        R.true("inner hole length l", any(abs(f["centroid"][0]-r["l"]) < 0.005 for f in planes), cite)
    description = find_key(result[2], "description") or ""
    # Recovered values and tolerances are cited data outputs, not geometry checks.
    R.eq("cited recovered values and tolerances in metadata", p.description, description, cite)
    R.eq("part number", p.code, find_key(result[2], "part_number"), "-")
    return R
