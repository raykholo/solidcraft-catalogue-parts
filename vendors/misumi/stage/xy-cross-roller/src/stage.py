"""Catalogue-driven manual stages; no guide or feed internals are inferred."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parent.parent / "data"
DIMENSIONS = read_csv(DATA / "dimensions.csv")
APPEARANCE = read_csv(DATA / "appearance.csv")
HOLES = read_csv(DATA / "table-holes.csv")
OPTIONS = read_csv(DATA / "alterations.csv")
THREADS = sorted({r["thread"] for r in HOLES})
CENTRE_THREADS = sorted({r["value"] for r in DIMENSIONS if r["name"] == "center_thread" and r["value"]})
MAX_HOLES = max(sum(h["code"] == code for h in HOLES) for code in {h["code"] for h in HOLES})
INFO = read_csv(DATA / "family.csv")[0]

def typed(value):
    return num(value) if isinstance(value, str) else value
ROWS = {}
for row in DIMENSIONS + APPEARANCE:
    ROWS.setdefault(row["code"], {})[row["name"]] = num(row["value"])

class CodeError(ValueError):
    """Unsupported codes always have an actionable explanation."""

@dataclass
class Stage:
    code: str
    base_code: str
    option: str
    d: dict
    holes: list
    alteration: dict

    @property
    def vertical(self): return INFO["axis"] == "Z"

    @property
    def description(self):
        return (f"{self.code}: MISUMI Economy manual positioning stage, neutral travel. "
                f"Alteration: {self.alteration['description']}. "
                "Guide and feed internals omitted; guide clearance, plate thickness split, support webs, "
                "feed and clamp shapes (appearance, approximate). Nominal catalogue mounting interfaces.")

    @property
    def material(self): return INFO["material"]

    @property
    def parameters(self):
        p = dict(self.d)
        for i in range(MAX_HOLES):
            h = self.holes[i] if i < len(self.holes) else self.holes[0]
            for k in ("x", "y", "depth"): p[f"h{i}_{k}"] = typed(h[k])
        for k in ("feed1_turn", "feed2_turn", "mirror", "flip", "show_feed", "disc", "opposed"):
            p[k] = typed(self.alteration[k])
        if not self.vertical and self.option in ("A", "AR", "AZ", "AZR"):
            p["feed_start_x1"] = 0
            if INFO["axis"] == "X": p["feed_start_y1"] = p["width"]/2 + p["feed_tail"]
            if INFO["axis"] == "XY": p["feed_start_x2"] = 0
            p["mount_x0"] = -p["feed_diameter"]/4
            p["mount_x1"] = p["feed_diameter"]/4
            p["mount_centre_y"] = p["width"]/2
        return p

    @property
    def body_names(self):
        names = ["Base", "Table"]
        if self.vertical: names.append("Support (appearance, approximate)")
        if self.parameters["show_feed"]:
            names += ["Feed 1 (appearance, approximate)"]
            if INFO["axis"] == "XY": names.append("Feed 2 (appearance, approximate)")
            if not self.vertical: names.append("Feed mount (appearance, approximate)")
        names.append("Clamp (appearance, approximate)")
        if self.parameters["disc"]: names.append("Disc clamp (appearance, approximate)")
        if self.parameters["opposed"]: names.append("Opposed clamp (appearance, approximate)")
        return names


def from_row(code, row, holes, alteration):
    """Construct a part from independently resolved package tables."""
    base = row["code"]
    return Stage(code, base, alteration["option"],
                 {k: typed(v) for k, v in row.items() if k not in ("code", "key")},
                 [{k: typed(v) if k in ("x", "y", "depth") else v for k, v in h.items()} for h in holes], alteration)


def parse(code):
    raw = code.strip().upper()
    base, option = raw, "default"
    if base not in ROWS:
        base, sep, option = raw.rpartition("-")
        if not sep or base not in ROWS:
            bits = raw.split("-", 2)
            if len(bits) == 3 and bits[0]+"-"+bits[1] in ROWS:
                raise CodeError("Unsupported alteration; select a single option listed for this family")
            raise CodeError("Unsupported catalogue size or ordering code")
    alteration = next((r for r in OPTIONS if r["option"] == option), None)
    if alteration is None:
        raise CodeError("Unsupported alteration; select a single option listed for this family")
    holes = [h for h in HOLES if h["code"] == base]
    return from_row(raw, {"code": base, **ROWS[base]}, holes, alteration)


def commands(s, symbolic=False):
    """One geometry definition drives Python and the configuration model.

    Literal thread alternatives are individually suppressed in the parametric
    model; their topology, positions and depths remain catalogue-driven.
    """
    p = s.parameters
    c, feature_columns = [], []
    def add(command, **params): c.append({"command": command, "params": params})
    def v(expr): return expr if symbolic else eval(expr, {"__builtins__": {}}, p)
    def vec(*expr): return [v(x) if isinstance(x, str) else x for x in expr]
    def suppress(name, active):
        if symbolic:
            feature_columns.append(name)
            add("timeline.suppress", feature=name, suppressed=True)
    def box(name, x0, x1, y0, y1, z0, z1):
        add("sketch.create", name=name+" profile", plane={"origin":vec(0,0,z0), "x_dir":[1,0,0], "y_dir":[0,1,0]})
        add("sketch.line", points=[vec(x0,y0),vec(x1,y0),vec(x1,y1),vec(x0,y1)],closed=True)
        add("sketch.finish")
        add("solid.extrude", name=name, body_name=name, distance=v(f"({z1}) - ({z0})"),operation="new")
        add("browser.visibility", items=[name+" profile"],visible=False)
    def cylinder(name, diameter, height, base, axis, target=None):
        kw = dict(diameter=v(diameter),height=v(height),base=vec(*base),axis=axis,name=name)
        if target: kw.update(operation="cut",targets=[target])
        else: kw.update(body_name=name, operation="new")
        add("solid.cylinder", **kw)
    add("component.create", name="Stage")
    if not s.vertical:
        box("Base","-width/2","width/2","-width/2","width/2","0","height/2-gap")
        box("Table","-width/2","width/2","-width/2","width/2","height/2","height")
        front = {"origin":vec(0,0,"height"),"x_dir":[1,0,0],"y_dir":[0,1,0]}
    else:
        box("Base","-width/2","width/2","0","base_length","0","base_thickness")
        # XZ table faces toward -Y, mounted above the support base.
        box("Table","-width/2","width/2","0","stage_depth/2","table_bottom","table_bottom+width")
        box("Support (appearance, approximate)","-width/2","width/2","stage_depth/2+gap","stage_depth","base_thickness","table_bottom+width")
        front = {"origin":vec(0,0,"table_bottom+width/2"),"x_dir":[1,0,0],"y_dir":[0,0,1]}
    # Base mounting holes. Only ZSG25 has an unlabelled edge offset;
    # printed pitches, row datums, diameters and counterbores are checked.
    for i,(sx,sy) in enumerate(( (sx,sy) for sx in [-1,1] for sy in [-1,1])):
        x=f"{sx}*base_pitch_x/2"
        y=f"{sy}*base_pitch_y/2" if not s.vertical else f"base_hole_origin+{sy}*base_pitch_y/2"
        top="base_thickness" if s.vertical else "height/2-gap"
        cylinder(f"Mount {i}","hole",top,(x,y,"0"),"Z","Base")
        if symbolic or p["counterbore"]:
            nm=f"Counterbore {i}"
            cylinder(nm,"cb_tool_diameter","cb_tool_depth",(x,y,f"({top})-cb_tool_depth"),"Z","Base")
            suppress(nm,p["counterbore"]>0)
    # Thread groups use point sketches on the catalogue datum, so hole depths
    # and cosmetic thread lengths follow the same values on both paths.
    for i in range(MAX_HOLES if symbolic else len(s.holes)):
        threads=THREADS if symbolic else (s.holes[i]["thread"],)
        for thread in threads:
            nm=f"Table thread {i} {thread}"
            add("sketch.create",name=nm+" sketch",plane=front)
            add("sketch.point",point=vec(f"h{i}_x",f"h{i}_y"))
            add("sketch.finish")
            add("solid.hole",sketch=nm+" sketch",thread=thread,depth=v(f"h{i}_depth"),targets=["Table"],name=nm)
            suppress(nm,True)
            add("browser.visibility",items=[nm+" sketch"],visible=False)
    # Central PG mounting thread, or the SG locating dowel.
    for thread in (CENTRE_THREADS if symbolic else ((s.d["center_thread"],) if s.d["center_thread"] else ())):
        nm="Centre thread "+thread
        add("sketch.create",name=nm+" sketch",plane=front)
        add("sketch.point",point=[0,0]); add("sketch.finish")
        add("solid.hole",sketch=nm+" sketch",thread=thread,depth=v("center_tool_depth"),targets=["Table"],name=nm)
        suppress(nm,True)
        add("browser.visibility",items=[nm+" sketch"],visible=False)
    if symbolic or p["dowel_diameter"]:
        if s.vertical:
            cylinder("Front dowel","dowel_tool_diameter","dowel_tool_depth",("0","0","table_bottom+width/2"),"Y","Table")
        else:
            cylinder("Front dowel","dowel_tool_diameter","dowel_tool_depth",("0","0","height-dowel_tool_depth"),"Z","Table")
        suppress("Front dowel",True)
    if not s.vertical and (symbolic or p["back_dowel_depth"]):
        cylinder("Back dowel","dowel_tool_diameter","back_tool_depth",("0","0","0"),"Z","Base")
        suppress("Back dowel",True)
    # Feed and clamp exteriors are deliberately simple appearance bodies.
    # Their listed diameters and default-code projection datums are printed.
    # Rotation/mirroring parameters implement the catalogue alteration diagrams.
    feeds = 2 if INFO["axis"]=="XY" else 1
    for i in range(feeds):
        nm=f"Feed {i+1} (appearance, approximate)"
        if symbolic or p["show_feed"]:
            # A sketch circle extruded along a movable local plane permits all
            # orientation alternatives without non-parametric body transforms.
            if s.vertical:
                origin=vec("mirror * feed_side", "stage_depth/2", "table_bottom+width+feed_extension")
                xd,yd=[1,0,0],[0,1,0] # normal +Z, body begins below tip
                origin[2]=v("table_bottom+width")
                length="feed_extension"
                # Side options rotate the appearance cylinder into +/-X.
                turn="feed1_turn"
                # sin/cos are used only in expressions (angles in degrees).
                if symbolic:
                    xd=["mirror*cos(feed1_turn * 90 deg)",0,"-sin(feed1_turn * 90 deg)"]
                    yd=[0,"mirror",0]
                    origin=["mirror*(feed_side*cos(feed1_turn * 90 deg)+width/2*sin(feed1_turn * 90 deg))", "stage_depth/2", "table_bottom+width/2+width/2*cos(feed1_turn * 90 deg)"]
                else:
                    import math
                    a=p[turn]*math.pi/2; xd=[p["mirror"]*math.cos(a),0,-math.sin(a)];yd=[0,p["mirror"],0]
                    origin=[p["mirror"]*(p["feed_side"]*math.cos(a)+p["width"]/2*math.sin(a)), p["stage_depth"]/2, p["table_bottom"]+p["width"]/2+p["width"]/2*math.cos(a)]
            else:
                # Feed 1 starts at the lower projection, feed 2 at the right.
                turn=f"feed{i+1}_turn"
                import math
                if symbolic:
                    a=f"{turn} * 90 deg"
                    xd=[f"cos({a})",f"sin({a})",0];yd=[0,0,"mirror"]
                    origin=[f"mirror * (feed_start_x{i+1} * cos({a}) - feed_start_y{i+1} * sin({a}))",f"feed_start_x{i+1} * sin({a}) + feed_start_y{i+1} * cos({a})",f"height/2 + flip*(feed_z{i+1}-height/2)"]
                    # Mirroring the origin leaves the local axis mirrored too.
                    xd[0]=f"mirror * cos({a})"
                else:
                    a=p[turn]*math.pi/2;co,si=math.cos(a),math.sin(a)
                    xd=[p["mirror"]*co,si,0];yd=[0,0,p["mirror"]]
                    ox,oy=p[f"feed_start_x{i+1}"],p[f"feed_start_y{i+1}"]
                    origin=[p["mirror"]*(ox*co-oy*si),ox*si+oy*co,p["height"]/2+p["flip"]*(p[f"feed_z{i+1}"]-p["height"]/2)]
                length=f"feed_length{i+1}"
            add("sketch.create",name=nm+" profile",plane={"origin":origin,"x_dir":xd,"y_dir":yd})
            add("sketch.circle.center",center=[0,0],diameter=v("feed_diameter"))
            add("sketch.finish")
            add("solid.extrude",distance=v(length),name=nm,body_name=nm,operation="new")
            suppress(nm,True)
            add("browser.visibility",items=[nm+" profile"],visible=False)
    if not s.vertical and (symbolic or p["show_feed"]):
        nm="Feed mount (appearance, approximate)"
        box(nm,"(mirror+1)*mount_x0/2+(mirror-1)*mount_x1/2", "(mirror+1)*mount_x1/2+(mirror-1)*mount_x0/2",
            "mount_centre_y-mount_half_y","mount_centre_y+mount_half_y",
            "height/2+flip*(feed_z1-height/2+mount_z_offset)-mount_half_z",
            "height/2+flip*(feed_z1-height/2+mount_z_offset)+mount_half_z")
        suppress(nm,True)
    # Clamp shaft is outside the table and never changes its mounting holes.
    clamp_z="table_bottom+width/2" if s.vertical else "height/2"
    cylinder("Clamp (appearance, approximate)","clamp_diameter","clamp_extension",("mirror*width/2+(mirror-1)*clamp_extension/2","stage_depth/2" if s.vertical else "0",clamp_z),"X")
    for key,nm in [("disc","Disc clamp (appearance, approximate)"),("opposed","Opposed clamp (appearance, approximate)")]:
        if symbolic or p[key]:
            x="-width/2-clamp_extension" if key=="opposed" else "width/2"
            cylinder(nm,"disc_diameter" if key=="disc" else "clamp_diameter","clamp_extension",(x,"0",clamp_z),"X")
            suppress(nm,True)
    if not symbolic:
        add("component.metadata.set",component="Stage",part_number=s.code,description=s.description,material=s.material)
        add("document.metadata.set",values={"part_number":s.code,"description":s.description})
    return (c,feature_columns) if symbolic else c


def enabled(s):
    """Exact feature set for one configuration; no numerical spec is relaxed."""
    names={f"Table thread {i} {h['thread']}" for i,h in enumerate(s.holes)}
    if s.d["counterbore"]: names.update(f"Counterbore {i}" for i in range(4))
    if s.d["center_thread"]: names.add("Centre thread "+s.d["center_thread"])
    if s.d["dowel_diameter"]: names.add("Front dowel")
    if s.d["back_dowel_depth"]: names.add("Back dowel")
    if typed(s.alteration["show_feed"]):
        names.add("Feed 1 (appearance, approximate)")
        if INFO["axis"]=="XY": names.add("Feed 2 (appearance, approximate)")
        if not s.vertical: names.add("Feed mount (appearance, approximate)")
    if typed(s.alteration["disc"]): names.add("Disc clamp (appearance, approximate)")
    if typed(s.alteration["opposed"]): names.add("Opposed clamp (appearance, approximate)")
    return names


def parse_build(code):
    s=parse(code)
    return s,commands(s)
