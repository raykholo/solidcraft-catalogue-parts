"""MISUMI Economy bearings with housings (rectangular block, bottom mounting: single and double bearing; L-shape): ordering-code
parser, command builder and spec check shared by vendors/misumi/lhb/{block-single,block-double,l-shape}. Every dimension comes from the
calling generator's data/*.csv.

Frame: the bearing axis runs along Y, the block is centred on x = 0, its base sits on z = 0 and its front face on y = 0. The bearing axis
is h (the ordering option) above the base, the total height is H = h + H_offset. The bearing body is the nominal envelope of
vendors/misumi/bearing/ball-bearing.
"""
from __future__ import annotations
import importlib
import math
import re
from dataclasses import dataclass
from pathlib import Path
from runtime.appearance import APPX
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug
from runtime.table import read_csv, num

ball_bearing = importlib.import_module("vendors.misumi.bearing.ball-bearing.src.bearing")


class CodeError(ValueError):
    """The ordering code is not valid; the message says why."""


class Family:
    """The tables of one generator folder. kind: single | double | lshape."""

    def __init__(self, folder: Path, kind: str):
        data = Path(folder) / "data"
        self.kind = kind
        self.stem = {"single": "E-LBGBK", "double": "E-LBGBW", "lshape": "E-LBGLK"}[kind]
        self.page = {"single": "839", "double": "840", "lshape": "841"}[kind]
        self.example = {"single": "E-LBGBK6000ZZ-30", "double": "E-LBGBW6000ZZ-40-30", "lshape": "E-LBGLK6000ZZ-30"}[kind]
        self.types = {r["type"]: r for r in read_csv(data / "types.csv")}
        self.rows = {int(r["bearing"]): {k: num(v) for k, v in r.items()} for r in read_csv(data / "sizes.csv")}
        self.excluded = {int(r["bearing"]): r["reason"] for r in read_csv(data / "excluded.csv")}
        self.alterations = read_csv(data / "alterations.csv")
        self.appearance = {r["name"]: num(r["value"]) for r in read_csv(data / "appearance.csv")}
        t = r"(\d{1,3})-" if kind == "double" else ""
        self.pattern = re.compile(r"^(" + self.stem + r"(?:SA|S|B|A)?)(\d{3,4})ZZ-" + t + r"(\d{1,3})(-KKC|-KCC)?(-NA)?$")
        form = f"{self.stem}[B|A|SA|S]<bearing>ZZ-" + ("<T>-" if kind == "double" else "") + "<h>[-KKC|-KCC][-NA]"
        self.shape = f"expected {form}, e.g. {self.example} (p.{self.page})"

    @property
    def bearings(self):
        return 2 if self.kind == "double" else 1

    def chamfer(self, alt: str, d: int) -> int:
        if not alt:
            return 0
        for r in self.alterations:
            if r["code"] == alt and int(r["d_min"]) <= d <= int(r["d_max"]):
                return int(r["chamfer"])
        raise CodeError(f"alteration {alt} has no size for bearing bore d {d} (p.{self.page})")

    def ring(self, D) -> float:
        """Ring thickness, also its groove depth, front land and inward projection (appearance)."""
        for limit in (19, 32, 47, 62):
            if D <= limit:
                return self.appearance[f"ring_t_D{limit}"]
        raise CodeError(f"no ring size for D {D}")

    def parse(self, code: str) -> "Part":
        m = self.pattern.match(code.strip().upper())
        if not m:
            raise CodeError(f"{pyrepr(code)}: {self.shape}")
        g = m.groups()
        typ, brg = g[0], int(g[1])
        t = int(g[2]) if self.kind == "double" else None
        h, alt, na = int(g[-3]), (g[-2] or "")[1:], bool(g[-1])
        name = f"{typ}{brg}ZZ"
        if brg in self.excluded:
            raise CodeError(f"{name}: bearing {brg} is not modelled: {self.excluded[brg]} (p.{self.page})")
        if brg not in self.rows:
            raise CodeError(f"{name}: bearing {brg} is not in the table of {self.stem}; the sizes are {pylist(sorted(self.rows))} (p.{self.page})")
        row = self.rows[brg]
        if self.kind == "double" and t not in choices(row["T_choices"]):
            raise CodeError(f"{name}: width T {t} is not offered for bearing {brg}; the choices are {pylist(choices(row['T_choices']))} (p.{self.page})")
        if h not in choices(row["h_choices"]):
            raise CodeError(f"{name}: height h {h} is not offered for bearing {brg}; the choices are {pylist(choices(row['h_choices']))} (p.{self.page})")
        return Part(self, typ, brg, h, t if self.kind == "double" else row["T"], alt, na, row)


def choices(value):
    return [int(x) for x in str(value).split("|")]


def pylist(values):
    return "[" + ", ".join(str(v) for v in values) + "]"


def pyrepr(s):
    return '"' + s + '"' if "'" in s and '"' not in s else "'" + s + "'"


def g(value):
    return f"{float(value):g}"


@dataclass
class Part:
    family: Family
    type: str
    brg: int
    h: int
    T: int
    alt: str
    na: bool
    row: dict

    @property
    def code(self):
        t = f"{self.T}-" if self.family.kind == "double" else ""
        return f"{self.type}{self.brg}ZZ-{t}{self.h}" + (f"-{self.alt}" if self.alt else "") + ("-NA" if self.na else "")

    @property
    def H(self):
        return self.h + self.row["H_offset"]

    @property
    def cc(self):
        return self.family.chamfer(self.alt, self.row["d"])

    @property
    def inferred(self):
        return set(str(self.row["inferred"] or "").split("|")) - {""}

    @property
    def materials(self):
        return self.family.types[self.type]

    @property
    def housing_material(self):
        m = self.materials
        return m["housing_material"] + ("; " + m["surface"] if m["surface"] else "")

    @property
    def description(self):
        r, kind = self.row, self.family.kind
        shape = {"single": "single bearing, rectangular block, bottom mounting, with retaining ring",
                 "double": "double bearings, bottom mounting, without retaining ring",
                 "lshape": "single bearing, L-shape, with retaining ring"}[kind]
        s = (f"MISUMI Economy bearings with housing {self.code}: {shape}; bearing {self.brg}ZZ (d {g(r['d'])} x D {g(r['D'])} x B {g(r['B'])} mm), "
             f"axis height h {self.h} mm (+-0.02), total height H {g(self.H)} mm, width L {g(r['L'])} mm, lower bore dh {g(r['dh'])} mm")
        if kind == "lshape":
            s += (f", plate thickness T {g(self.T)} mm, depth W {g(r['W'])} mm, foot thickness S {g(r['S'])} mm, 2 holes d1 {g(r['d1'])} mm "
                  f"on L1 {g(r['L1'])} mm at W1 {g(r['W1'])} mm")
        else:
            n = 4 if kind == "double" else 2
            s += f", thickness T {g(self.T)} mm, {n} tapped holes {r['M']} on L1 {g(r['L1'])} mm"
            if kind == "double":
                s += f", G {g(r['G'])} mm"
        if self.alt:
            s += f", {self.alt} chamfer C{self.cc} on both top edges"
        if self.na:
            s += ", bearings and retaining rings not assembled" if kind != "double" else ", bearings not assembled"
        return s + f". Bearing internals are omitted and unprinted details are {APPX}."


def commands(s: Part) -> list[dict]:
    f, r = s.family, s.row
    out: list[dict] = []

    def add(c, **p):
        out.append({"command": c, "params": p})
    L, H, T, h, D, B = r["L"], s.H, s.T, s.h, r["D"], r["B"]
    body = "Housing"
    add("component.create", name=s.code)
    add("sketch.create", plane={"origin": [0, T, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name="Profile")
    add("sketch.line", points=[[-L / 2, 0], [L / 2, 0], [L / 2, H], [-L / 2, H]], closed=True)
    add("sketch.finish")
    add("solid.extrude", distance=T, name="Block", body_name=body)
    if f.kind == "lshape":
        add("solid.box", length=L, width=r["W"] - T, height=r["S"], corner=[-L / 2, T - r["W"], 0], operation="join", targets=[body], name="Foot")
    sketches = ["Profile"]
    if s.cc:
        c = s.cc
        for label, sx in (("left", -1), ("right", 1)):
            sk = f"Chamfer sketch {label}"
            add("sketch.create", plane={"origin": [0, T, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=sk)
            add("sketch.line", points=[[sx * L / 2, H], [sx * (L / 2 - c), H], [sx * L / 2, H - c]], closed=True)
            add("sketch.finish")
            add("solid.extrude", distance=T, operation="cut", targets=[body], name=f"Chamfer {label}")
            sketches.append(sk)
    if f.kind == "double":
        for i, y in ((1, -1), (2, T - B)):
            add("solid.cylinder", diameter=D, height=B + 1, base=[0, y, h], axis="Y", operation="cut", targets=[body], name=f"Bearing seat {i}")
        add("solid.cylinder", diameter=r["dh"], height=T + 2, base=[0, -1, h], axis="Y", operation="cut", targets=[body], name="Lower bore")
    else:
        rt = f.ring(D)
        add("solid.cylinder", diameter=D, height=T - f.appearance["front_land"] + 1, base=[0, f.appearance["front_land"], h], axis="Y", operation="cut", targets=[body], name="Bearing seat")
        add("solid.cylinder", diameter=r["dh"], height=T + 1, base=[0, -1, h], axis="Y", operation="cut", targets=[body], name="Lower bore")
        add("solid.cylinder", diameter=D + 2 * rt, height=rt, base=[0, f.appearance["front_land"] + B + f.appearance["axial_gap"], h], axis="Y", operation="cut", targets=[body], name=f"Ring groove {APPX}")
    if f.kind == "lshape":
        for i, sx in ((1, -1), (2, 1)):
            add("solid.cylinder", diameter=r["d1"], height=r["S"] + 2, base=[sx * r["L1"] / 2, T - r["W1"], -1], axis="Z", operation="cut",
                targets=[body], name=f"Mounting hole {i}")
    else:
        ys = [T / 2] if f.kind == "single" else [r["G"], T - r["G"]]
        add("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, -1, 0]}, name="Thread sketch")
        for sx in (-1, 1):
            for y in ys:
                add("sketch.point", point=[sx * r["L1"] / 2, -y])
        add("sketch.finish")
        add("solid.hole", sketch="Thread sketch", thread=r["M"], depth=f.appearance["thread_depth_factor"] * int(str(r["M"])[1:]),
            targets=[body], name=f"Mounting thread {r['M']}")
        sketches.append("Thread sketch")
    add("browser.visibility", items=sketches, visible=False)
    gap = f.appearance["na_gap"]
    if f.kind == "double":
        places = [(1, 0 - (B + gap) * int(s.na)), (2, T - B + (B + gap) * int(s.na))]
    else:
        rt = f.ring(D)
        places = [(1, f.appearance["front_land"] - (T + gap) * int(s.na))]
    material = s.materials["bearing_material"]
    for i, y in places:
        name = f"Bearing {i}"
        add("component.create", name=name)
        for cmd in ball_bearing.geometry(r["d"], D, B):
            p = dict(cmd["params"])
            p.update(base=[0, y, h], axis="Y", name=f"{name} {p['name']}")
            if "body_name" in p:
                p["body_name"] = name
            if "targets" in p:
                p["targets"] = [name]
            add(cmd["command"], **p)
        add("component.metadata.set", component=name, part_number=f"{s.brg}ZZ", description=f"Deep groove ball bearing {s.brg}ZZ envelope", material=material)
    if f.kind != "double":
        rt = f.ring(D)
        y = f.appearance["front_land"] + B + f.appearance["axial_gap"] - (2 * T + 2 * gap) * int(s.na)
        name = "Retaining ring"
        add("component.create", name=name)
        add("solid.cylinder", diameter=D + 2 * rt, height=rt, base=[0, y, h], axis="Y", operation="new", body_name=name, name=f"{name} {APPX}")
        add("solid.cylinder", diameter=D - 2 * rt, height=rt, base=[0, y, h], axis="Y", operation="cut", targets=[name], name=f"{name} opening {APPX}")
        gw = f.appearance["ring_gap_factor"] * rt
        add("solid.box", length=gw, width=rt, height=D / 2 + rt + 1, corner=[-gw / 2, y, h - D / 2 - rt - 1], operation="cut",
            targets=[name], name=f"{name} gap {APPX}")
        add("component.metadata.set", component=name, part_number=name, description=f"Internal retaining ring {APPX}",
            material=s.materials["ring_material"])
    add("component.metadata.set", component=s.code, part_number=s.code, description=s.description, material=s.housing_material)
    add("document.metadata.set", values={"part_number": s.code, "description": s.description})
    return out


def check(s: Part, sc, out, measure=run_measure):
    """Compare the built assembly with every published cell; cells read from a merged cell (data column `inferred`) are not dimension-checked."""
    f, r = s.family, s.row
    names = ["Housing"] + [f"Bearing {i + 1}" for i in range(f.bearings)] + ([] if f.kind == "double" else ["Retaining ring"])
    cmds = [{"command": "inspect.measure", "params": {}}, {"command": "model.threads", "params": {}},
            {"command": "component.metadata", "params": {"component": s.code}}, {"command": "document.metadata", "params": {}}]
    cmds += [{"command": "model.faces", "params": {"body": n}} for n in names]
    res = measure(sc, cmds, out, slug(s.code))
    bodies = {b["name"]: b for b in res[0]["bodies"]}
    faces = {n: (x["faces"] if isinstance(x, dict) else x[0]["faces"]) for n, x in zip(names, res[4:])}
    R = Rows()
    cite = f"S1 p.{f.page}"
    R.eq("closed bodies (housing, bearings, ring)", len(names), sum(1 for b in res[0]["bodies"] if b["closed"]), cite)

    def size(n, i):
        return bodies[n]["bbox"]["max"][i] - bodies[n]["bbox"]["min"][i] if n in bodies else None

    def known(*cols):
        return not (s.inferred & set(cols))

    def cylinders(n, radius, axis):
        return [x["cylinder"]["origin"] for x in faces[n] if x.get("cylinder") and abs(x["cylinder"]["radius"] - radius) < 5e-4
                and abs(abs(x["cylinder"]["axis"][axis]) - 1) < 1e-6]

    def planes(n, axis):
        return [x["centroid"][axis] for x in faces[n] if x.get("plane_normal") and abs(abs(x["plane_normal"][axis]) - 1) < 1e-6]

    def on_axis(n, radius):
        return any(abs(o[0]) < .005 and abs(o[2] - s.h) < .005 for o in cylinders(n, radius, 1))

    R.num("width L (housing X)", r["L"], size("Housing", 0), .005, cite)
    R.num("total height H = h + offset (housing Z)", s.H, size("Housing", 2), .005, cite)
    if f.kind == "lshape":
        if known("W"):
            R.num("depth W (housing Y)", r["W"], size("Housing", 1), .005, cite)
        if known("T"):
            R.true(f"plate thickness T = {s.T}", any(abs(y - s.T) < .005 for y in planes("Housing", 1)), cite)
        if known("S"):
            R.true(f"foot thickness S = {r['S']:g}", any(abs(z - r["S"]) < .005 for z in planes("Housing", 2)), cite)
    elif f.kind == "double" or known("T"):
        R.num("thickness T (housing Y)", s.T, size("Housing", 1), .005, cite)
    R.true(f"bearing seat D = {r['D']:g} on the axis h = {s.h}", on_axis("Housing", r["D"] / 2), cite)
    R.true(f"lower bore dh = {r['dh']:g} on the axis h = {s.h}", on_axis("Housing", r["dh"] / 2), cite)
    for i in range(f.bearings):
        n = f"Bearing {i + 1}"
        R.num(f"{n} outer diameter D", r["D"], size(n, 0), .005, cite)
        if known("B"):
            R.num(f"{n} width B", r["B"], size(n, 1), .005, cite)
        R.true(f"{n} bore d = {r['d']:g} on the axis", on_axis(n, r["d"] / 2), cite)
    holes = {(round(x["cylinder"]["origin"][0], 3), round(x["cylinder"]["origin"][1], 3)) for x in faces["Housing"]
             if x.get("cylinder") and abs(abs(x["cylinder"]["axis"][2]) - 1) < 1e-6}
    if f.kind == "lshape":
        if known("d1"):
            R.true(f"2 mounting holes d1 = {r['d1']:g}", len({round(o[0], 3) for o in cylinders("Housing", r["d1"] / 2, 2)}) == 2, cite)
    else:
        n = 4 if f.kind == "double" else 2
        threads = res[1]["threads"]
        R.eq(f"{n} tapped holes", n, len(threads), cite)
        if known("M"):
            R.true(f"thread {r['M']}", all(t["designation"] == r["M"] for t in threads), cite)
        if f.kind == "single" and known("T"):
            R.true("tapped holes at T/2", {y for _, y in holes} == {round(s.T / 2, 3)}, cite)
    if f.kind == "lshape":
        R.true("mounting holes at T - W1", {y for _, y in holes} == {round(s.T - r["W1"], 3)}, cite)
    elif f.kind == "double":
        R.true("mounting holes at G from each end", {y for _, y in holes} == {round(r["G"], 3), round(s.T - r["G"], 3)}, cite)
    if known("L1"):
        R.true(f"mounting hole spacing L1 = {r['L1']:g}", {x for x, _ in holes} == {round(-r["L1"] / 2, 3), round(r["L1"] / 2, 3)}, cite)
    if s.cc:
        slopes = [x for x in faces["Housing"] if x.get("plane_normal") and abs(abs(x["plane_normal"][0]) - math.sqrt(.5)) < 1e-4
                  and abs(x["plane_normal"][2] - math.sqrt(.5)) < 1e-4]
        R.true(f"{s.alt} chamfer C{s.cc} on both top edges", len(slopes) == 2 and all(
            abs(abs(x["centroid"][0]) + x["centroid"][2] - (r["L"] / 2 + s.H - s.cc)) < .005 for x in slopes), cite)
    if s.na:
        R.true("loose bearings clear of the housing", all(
            bodies[f"Bearing {i + 1}"]["bbox"]["max"][1] < 0 or bodies[f"Bearing {i + 1}"]["bbox"]["min"][1] > s.T for i in range(f.bearings)),
            cite, "placement is appearance")
    R.eq("part number metadata", s.code, (res[2].get("metadata") or res[2]).get("part_number"), "-")
    R.eq("design part number", s.code, find_key(res[3], "part_number"), "-")
    return R


def view(s: Part):
    return [("", {"target": [0, s.T / 2, s.H / 2], "yaw": -0.7, "pitch": 0.45, "distance": max(110, s.row["L"] * 3, s.H * 3)})]
