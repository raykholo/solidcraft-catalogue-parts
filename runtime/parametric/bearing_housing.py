"""Parametric form of the MISUMI Economy bearings with housings (runtime/bearing_housing.py): the package tables and manifest, the one
parameter-driven model with its configuration table and rules, and the end-to-end proof. Used by the three folders' parametric/*.py."""
from __future__ import annotations
from runtime import bearing_housing as bh
from runtime.parametric import kit as pk
from runtime.parametric.manifest import write_manifest
from runtime.table import read_csv

SUFFIXES = ["", "B", "A", "SA", "S"]
THREADS = ["M4", "M5", "M6", "M8", "M10"]
NAMES = {"single": "single bearing, rectangular block, bottom mounting (E-LBGBK)",
         "double": "double bearings, bottom mounting (E-LBGBW)", "lshape": "single bearing, L-shape (E-LBGLK)"}
TEXT = {"type": "text", "min": 1, "max": 3, "escape": "[0-9]"}


def family(gen_dir, kind):
    return bh.Family(gen_dir, kind)


def write_package(pkg, gen_dir, kind):
    f, data = family(gen_dir, kind), gen_dir / "data"
    sizes = read_csv(data / "sizes.csv")
    header = list(sizes[0]) + ["kkc", "rt"]
    pk.write_csv(pkg / "tables/sizes.csv", header,
                 [list(r.values()) + [f.chamfer("KKC", int(r["d"])), "" if kind == "double" else f.ring(float(r["D"]))] for r in sizes])
    for name in ("types", "excluded"):
        rows = read_csv(data / f"{name}.csv")
        pk.write_csv(pkg / f"tables/{name}.csv", list(rows[0]) if rows else ["bearing", "reason", "source", "page", "status"], [list(r.values()) for r in rows])
    cite = ["S1", f"p.{f.page}", "published"]
    params = [("kind", kind), ("stem", f.stem), ("page", f.page), ("shape", f.shape),
              ("bearings", "|".join(str(b) for b in sorted(f.rows))), ("kcc", f.chamfer("KCC", 10))]
    pk.write_csv(pkg / "tables/params.csv", ["name", "value", "source", "page", "status"], [[k, v, *cite] for k, v in params])
    name = pkg.name
    t = r"\-{t}" if kind == "double" else ""
    template = f.stem.replace("-", r"\-") + r"[{mat: SA|S|B|A}]{brg}ZZ" + t + r"\-{h}[\-{alt: KKC|KCC}][\-NA:na]"
    lines = ['format = "solidcraft-generator/2"', f'id = "{name}"', f'name = "MISUMI Economy bearings with housings: {NAMES[kind]}"',
             'license = "CC0-1.0"', f'model = "{name}.sc"', "", "[parameters]", 'hc = { type = "int", min = 10, max = 80, unit = "mm" }',
             'cc = { type = "int", min = 0, max = 12 }', 'nl = { type = "int", min = 0, max = 1 }',
             'mtype = { type = "int", min = 0, max = 4 }']
    if kind == "double":
        lines.append('bt = { type = "int", min = 15, max = 60, unit = "mm" }')
    lines += ["", "# Ordering code; the second template takes any other text so that generator.rhai can refuse it with the shape message.",
              "[[template]]", f"pattern = '{template}'", "", "[[template]]", "pattern = '{raw}'", ""]
    for r in sizes:
        lines += [f'[rows."B{r["bearing"]}"]', f'source = "MISUMI Economy catalogue 2025 ({r["source"]}, sources.toml)"',
                  f'page = "{r["page"]}"', 'status = "needs_review"', ""]
    text = {"brg": {"type": "text", "min": 3, "max": 4, "escape": "[0-9]"}, "h": TEXT,
            "raw": {"type": "text", "min": 1, "max": 128, "escape": "[ -~]"}}
    if kind == "double":
        text["t"] = TEXT
    write_manifest(pkg / "generator.toml", "\n".join(lines), text)


def values(f, r):
    """Configuration row of one bearing: every user parameter as its expression."""
    kind = f.kind
    first = lambda col: bh.choices(r[col])[0]
    v = dict(brg=r["bearing"], mtype=0, bore=f"{r['d']} mm", od=f"{r['D']} mm", dh=f"{r['dh']} mm", bw=f"{r['B']} mm",
             hk=f"{r['H_offset']} mm", bl=f"{r['L']} mm", l1=f"{r['L1']} mm", hc=f"{first('h_choices')} mm", cc=0, nl=0,
             gap=f"{f.appearance['na_gap']} mm")
    v["bt"] = f"{first('T_choices') if kind == 'double' else r['T']} mm"
    if kind != "double":
        v["land"] = f"{f.appearance['front_land']} mm"
        v["clearance"] = f"{f.appearance['axial_gap']} mm"
        v["rt"] = f"{f.ring(float(r['D']))} mm"
        v["ringgap"] = f"{f.appearance['ring_gap_factor']}"
    if kind == "double":
        v["eg"] = f"{r['G']} mm"
    if kind == "lshape":
        v.update(lw=f"{r['W']} mm", w1=f"{r['W1']} mm", fs=f"{r['S']} mm", d1=f"{r['d1']} mm")
    return {k: str(x) for k, x in v.items()}


UNITLESS = {"brg", "mtype", "cc", "nl", "ringgap"}


def geometry(f, rows):
    kind = f.kind
    out = []

    def add(c, **p):
        out.append({"command": c, "params": p})
    first = values(f, rows[0])
    for k, x in first.items():
        add("parameters.add", name=k, expression=x.replace(" mm", ""), unit="" if k in UNITLESS else "mm")
    add("parameters.add", name="th", expression="hc + hk", unit="mm", comment="total height H")
    add("parameters.add", name="cs", expression="max(cc, 1) * 1 mm", unit="mm", comment="chamfer sketch size; the features are off when cc = 0")
    body = "Housing"
    add("component.create", name="Bearing housing")
    add("sketch.create", plane={"origin": [0, "bt", 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name="Profile")
    add("sketch.line", points=[["-bl / 2", 0], ["bl / 2", 0], ["bl / 2", "th"], ["-bl / 2", "th"]], closed=True)
    add("sketch.finish")
    add("solid.extrude", distance="bt", name="Block", body_name=body)
    if kind == "lshape":
        add("solid.box", length="bl", width="lw - bt", height="fs", corner=["-bl / 2", "bt - lw", 0], operation="join", targets=[body], name="Foot")
    sketches = ["Profile"]
    for label, s in (("left", "-"), ("right", "")):
        sk = f"Chamfer sketch {label}"
        add("sketch.create", plane={"origin": [0, "bt", 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, name=sk)
        add("sketch.line", points=[[f"{s}bl / 2", "th"], [f"{s}(bl / 2 - cs)", "th"], [f"{s}bl / 2", "th - cs"]], closed=True)
        add("sketch.finish")
        add("solid.extrude", distance="bt", operation="cut", targets=[body], name=f"Chamfer {label}")
        add("timeline.suppress", feature=f"Chamfer {label}", suppressed=True)
        sketches.append(sk)
    if kind == "double":
        for i, y in ((1, -1), (2, "bt - bw")):
            add("solid.cylinder", diameter="od", height="bw + 1 mm", base=[0, y, "hc"], axis="Y", operation="cut", targets=[body], name=f"Bearing seat {i}")
        add("solid.cylinder", diameter="dh", height="bt + 2 mm", base=[0, -1, "hc"], axis="Y", operation="cut", targets=[body], name="Lower bore")
    else:
        add("solid.cylinder", diameter="od", height="bt - land + 1 mm", base=[0, "land", "hc"], axis="Y", operation="cut", targets=[body], name="Bearing seat")
        add("solid.cylinder", diameter="dh", height="bt + 1 mm", base=[0, -1, "hc"], axis="Y", operation="cut", targets=[body], name="Lower bore")
        add("solid.cylinder", diameter="od + 2 * rt", height="rt", base=[0, "land + bw + clearance", "hc"], axis="Y", operation="cut", targets=[body],
            name=f"Ring groove {bh.APPX}")
    features = ["Chamfer left", "Chamfer right"]
    if kind == "lshape":
        for i, s in ((1, "-"), (2, "")):
            add("solid.cylinder", diameter="d1", height="fs + 2 mm", base=[f"{s}l1 / 2", "bt - w1", -1], axis="Z", operation="cut", targets=[body],
                name=f"Mounting hole {i}")
    else:
        ys = ["-(bt / 2)"] if kind == "single" else ["-eg", "-(bt - eg)"]
        add("sketch.create", plane={"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, -1, 0]}, name="Thread sketch")
        for s in ("-", ""):
            for y in ys:
                add("sketch.point", point=[f"{s}l1 / 2", y])
        add("sketch.finish")
        used = [m for m in THREADS if any(r["M"] == m for r in rows)]
        for m in used:      # one feature per thread size, created while a row of that size is live
            add("parameters.change", changes=values(f, next(r for r in rows if r["M"] == m)))
            name = f"Mounting thread {m}"
            add("solid.hole", sketch="Thread sketch", thread=m, depth=f.appearance["thread_depth_factor"] * int(m[1:]), targets=[body], name=name)
            add("timeline.suppress", feature=name, suppressed=True)
            features.append(name)
        add("parameters.change", changes=first)
        sketches.append("Thread sketch")
    add("browser.visibility", items=sketches, visible=False)
    places = ([(1, "0 mm - (bw + gap) * nl"), (2, "bt - bw + (bw + gap) * nl")] if kind == "double"
              else [(1, "land - (bt + gap) * nl")])
    for i, y in places:
        name = f"Bearing {i}"
        add("component.create", name=name)
        for cmd in bh.ball_bearing.geometry("bore", "od", "bw"):
            p = dict(cmd["params"])
            p.update(base=[0, y, "hc"], axis="Y", name=f"{name} {p['name']}")
            if "body_name" in p:
                p["body_name"] = name
            if "targets" in p:
                p["targets"] = [name]
            add(cmd["command"], **p)
    if kind != "double":
        name, y = "Retaining ring", "land + bw + clearance - (2 * bt + 2 * gap) * nl"
        add("component.create", name=name)
        add("solid.cylinder", diameter="od + 2 * rt", height="rt", base=[0, y, "hc"], axis="Y", operation="new", body_name=name, name=f"{name} {bh.APPX}")
        add("solid.cylinder", diameter="od - 2 * rt", height="rt", base=[0, y, "hc"], axis="Y", operation="cut", targets=[name],
            name=f"{name} opening {bh.APPX}")
        add("solid.box", length="ringgap * rt", width="rt", height="od / 2 + rt + 1 mm", corner=["-ringgap * rt / 2", y, "hc - od / 2 - rt - 1 mm"],
            operation="cut", targets=[name], name=f"{name} gap {bh.APPX}")
    return out, list(first), features


def model_rows(f, rows, features):
    out = []
    for r in rows:
        v = {f"param:{k}": x for k, x in values(f, r).items()}
        for name in features:
            v[f"suppress:{name}"] = True if name.startswith("Chamfer") else name != f"Mounting thread {r['M']}"
        out.append((f"B{r['bearing']}", v))
    return out


def rules(f, rows, ids):
    cond = lambda n, e: {"type": "parameter", "parameter": n, "operator": "eq", "expression": str(e)}
    allow = lambda n, es: {"type": "allow_parameter_values", "parameter": n, "expressions": es}
    out = [{"id": "nl-range", "name": "Loose parts: 0 or 1 (-NA)", "condition": {"type": "always"},
            "effect": {"type": "parameter_range", "parameter": "nl", "minimum": "0", "maximum": "1"}},
           {"id": "mtype-range", "name": "Material type 0 to 4", "condition": {"type": "always"},
            "effect": {"type": "parameter_range", "parameter": "mtype", "minimum": "0", "maximum": "4"}}]
    for r in rows:
        b = r["bearing"]
        out.append({"id": f"h-{b}", "name": f"Heights h offered for {b} (p.{f.page})", "condition": cond("brg", b),
                    "effect": allow("hc", [f"{x} mm" for x in bh.choices(r["h_choices"])])})
        out.append({"id": f"c-{b}", "name": f"Chamfers offered for {b} (p.{f.page})", "condition": cond("brg", b),
                    "effect": allow("cc", ["0", str(f.chamfer("KCC", int(r["d"]))), str(f.chamfer("KKC", int(r["d"])))])})
        if f.kind == "double":
            out.append({"id": f"t-{b}", "name": f"Widths T offered for {b} (p.{f.page})", "condition": cond("brg", b),
                        "effect": allow("bt", [f"{x} mm" for x in bh.choices(r["T_choices"])])})
    sizes = sorted({0} | {int(a["chamfer"]) for a in f.alterations})
    for label in ("left", "right"):
        for c in sizes:
            out.append({"id": f"chamfer-{label}-{c}", "name": f"Chamfer {label} when cc = {c}", "condition": cond("cc", c),
                        "effect": {"type": "drive_suppression", "feature": ids[f"Chamfer {label}"], "value": c == 0}})
    return out


def build(pkg, gen_dir, kind):
    write_package(pkg, gen_dir, kind)
    f = family(gen_dir, kind)
    rows = read_csv(gen_dir / "data/sizes.csv")
    commands, columns, features = geometry(f, rows)
    table = model_rows(f, rows, features)
    pk.build_model(pkg, f"{pkg.name}.sc", commands, columns, features, table, lambda ids: rules(f, rows, ids), table[0][0])


def part_from_result(gen_dir, kind):
    """The object the spec check takes, built from the Rhai result and the package tables (never from the Python parser)."""
    def make(R, res, code):
        pr = res["properties"]
        row = R.tables["sizes"][str(pr["brg"])]
        return bh.Part(family(gen_dir, kind), pr["type"], pr["brg"], pr["h"], pr["t"], pr["alt"], pr["na"], row)
    return make


def gen(here, kind, sample, extra_refusals, rebuild):
    return pk.Gen(gid=f"misumi.lhb.{here.parent.name}", sample=sample, pkg=here / here.parent.name, model=f"{here.parent.name}.sc",
                  part_from_result=part_from_result(here.parent, kind), extra_refusals=extra_refusals, rebuilds=[rebuild],
                  probes={}, free_param="hc", free_value=rebuild[2],
                  blocked=[{"what": "free parameter values on an inserted link (insert_design parameters ignored; set_link_parameters unknown)",
                            "needs": "needs #23175 (our draft, being finished)"}])
