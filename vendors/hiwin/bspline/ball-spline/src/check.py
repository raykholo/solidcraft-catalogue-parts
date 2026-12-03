"""Measure published envelopes, keyway and flange mounting geometry only."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug


def check(s, sc, out):
    cmds = [{"command": "inspect.measure", "params": {}}]
    cmds += [{"command": "model.faces", "params": {"body": f"{s.kind} Nut {i+1}"}} for i in range(s.count)]
    cmds += [{"command": "document.metadata", "params": {}}]
    r = run_measure(sc, cmds, out, slug(s.code))
    R = Rows()
    R.eq("closed bodies", s.count + 1, sum(bool(b["closed"]) for b in r[0]["bodies"]), "S1 p.5")
    bodies = r[0]["bodies"]
    shaft = next(b for b in bodies if b["name"] == "Shaft")
    span = lambda b, ax: b["bbox"]["max"][ax] - b["bbox"]["min"][ax]
    R.num("shaft length", s.length, span(shaft, 0), .005, "S1 p.5")
    R.num("shaft nominal diameter", s.size, span(shaft, 1), .005, "S1 p.25")
    for i in range(s.count):
        b = next(b for b in bodies if b["name"] == f"{s.kind} Nut {i+1}")
        f = r[i+1]
        faces = f["faces"] if isinstance(f, dict) else f[0]["faces"]
        cylinders = cyl_groups(faces)
        d = s.dims
        src = "S1 p.25"
        tag = f"nut {i+1}"
        R.num(f"{tag} length L", d["L"], span(b, 0), .005, src)
        R.true(f"{tag} outside cylinder D", round(d["D"]/2, 3) in cylinders, src)
        if s.kind == "FS":
            R.num(f"{tag} flange F", d["F"], span(b, 1), .005, src)
            xf = sorted(f["centroid"][0] for f in faces if f.get("plane_normal") and abs(f["plane_normal"][0]) > .999)
            R.true(f"{tag} flange shoulder Z1", any(abs(x-s.nut_start(i)-d["Z1"]) < .005 for x in xf), src)
            for name, dia in (("mounting", d["m1"]), ("counterbore", d["m2"])):
                holes = cylinders.get(round(dia/2, 3), [])
                R.eq(f"{tag} four {name} cylinders", d["hole_count"], len(holes), src)
                for j, (origin, axis) in enumerate(holes):
                    R.num(f"{tag} {name} {j+1} bolt circle", d["W"]/2, math.hypot(origin[1], origin[2]), .005, src)
                    phase = math.radians(d["hole_phase_deg"])
                    R.num(f"{tag} {name} {j+1} angular position Y", d["W"]/2*math.cos(phase), abs(origin[1]), .005, src)
                    R.num(f"{tag} {name} {j+1} angular position Z", d["W"]/2*math.sin(phase), abs(origin[2]), .005, src)
                if name == "counterbore":
                    # End-face rings at the counterbore floor verify depth independently.
                    R.true(f"{tag} counterbore depth t1", any(abs(x-s.nut_start(i)-d["t1"]) < .005 for x in xf), src)
        else:
            # Keyway position is appearance; its three published dimensions are checked.
            for axis, expected, label in ((0, d["l0"], "length l0"), (1, d["b"], "width b")):
                planes = [f["centroid"][axis] for f in faces if f.get("plane_normal") and abs(f["plane_normal"][axis]) > .999]
                if axis == 0:
                    planes = [x for x in planes if s.nut_start(i)+.005 < x < s.nut_start(i)+d["L"]-.005]
                R.true(f"{tag} keyway {label}", any(abs(abs(a-b)-expected)<.005 for a in planes for b in planes), src)
            floors = [f["centroid"][2] for f in faces if f.get("plane_normal") and abs(f["plane_normal"][2]) > .999]
            R.true(f"{tag} keyway depth t", any(abs(z-(d["D"]/2-d["t"])) < .005 for z in floors), src)
    R.eq("design part number", s.code, find_key(r[-1], "part_number"), "S1 p.5")
    return R
