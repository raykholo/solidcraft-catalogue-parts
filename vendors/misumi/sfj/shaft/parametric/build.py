#!/usr/bin/env python3
"""Build the parametric MISUMI shaft generator package (sfj-shaft/): the model sfj-shaft.sc, tables/*.csv and generator.toml.

The shaft is modelled ONCE: a cylinder D x L along X, an optional left and right step (cylinders of diameter P), tapped ends and flats, each
optional feature a feature of the model that a rule suppresses unless its option parameter is present ("absent" is a parameter value: a
length of 0 for the steps, a thread of 0 for the taps, -1 mm for a flat position). The configuration rows are the diameters of
data/diameters.csv (D, flat depth H, wrench flat W and l1). Run through solidcraft-cli:

    SC_CLI=<solidcraft-cli> python3 build.py [--out DIR]
"""
from __future__ import annotations
import argparse, csv, importlib, json, re, shutil, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from runtime.table import read_csv
from runtime.parametric import cli
from runtime.parametric.kit import package_files_json
from vendors.misumi.sfj.shaft.src.threaded import RULES as THREAD_RULES

sh = importlib.import_module("vendors.misumi.sfj.shaft.src.shaft")
PKG_NAME = "sfj-shaft"
PKG = HERE / PKG_NAME
DATA = HERE.parent / "data"
Dlist = sorted(sh.D_TABLE)

def g(v): return f"{v:g}"

def run(cmds, src=None, save=None):
    res, err = cli(cmds, src=src, save=save)
    if err: sys.exit(f"solidcraft-cli failed: {err}")
    return res

# ---- the tapped-end sizes each host face can carry (every size of every table that tapes that end) -------------------------
NO_PITCH = {2.6}              # M2.6 has no coarse ISO pitch: solid.hole refuses it ("give one, e.g. M2.6x0.25"), for the Python generator too
def sizes(*tables):
    out = set()
    for t in tables:
        for _, ms in t.values(): out |= set(ms)
    return sorted(out - NO_PITCH)
def step_sizes(*tables):
    out = set()
    for t in tables:
        for row in t.values(): out |= set(row["M"])
    return sorted(out)
L_SHAFT = sizes(*sh.FAM_TAP.values())
R_SHAFT = sizes(sh.FAM_TAP["Z"], sh.FAM_TAP["W"])
L_STEP = step_sizes(*sh.FAM_STEP.values())
R_STEP = step_sizes(sh.FAM_STEP["PH"])

# parameters: (name, creation value, unit, comment)
PARAMS = [("D", "50", "mm", "shaft diameter (row of data/diameters.csv)"), ("W", "41", "mm", "wrench flat width across flats (data/wrench.csv; D 6 and over)"),
          ("l1", "20", "mm", "wrench flat length (data/wrench.csv)"), ("H", "3", "mm", "flat surface depth FC / WFC (params.csv flat_depth_*)"),
          ("L", "100", "mm", "length L (main body for the stepped types)"), ("lkc", "0", "", "1 = LKC (0.1 mm length steps; tolerance text only)"),
          ("part_type", "E-PSFJ", "text", "catalogue type (E-PSFJ, E-SSFPG ...): material, tolerance class and finish only, no geometry"),
          ("F", "4", "mm", "left step length F (0 = no step)"), ("P", "40", "mm", "step diameter P"), ("T", "4", "mm", "right step length T (0 = no step)"),
          ("m_left", "3", "mm", "left tapped end: nominal thread M (0 = none)"), ("m_right", "3", "mm", "right tapped end: nominal thread N (0 = none)"),
          ("md", "0", "", "1 = MD: effective tap length M x 3 on the left end"),
          ("sc", "10", "mm", "SC: wrench flat position (-1 = none)"), ("sx", "10", "mm", "SX: distance to the second wrench flat set (-1 = none)"),
          ("wsc", "10", "mm", "WSC: position of the first of two wrench flats (-1 = none)"), ("xw", "10", "mm", "X: distance between the two WSC flats"),
          ("fc", "10", "mm", "FC: length of the flat surface (-1 = none)"), ("fa", "10", "mm", "FC from the left end: A (-1 = from the right)"),
          ("fe", "10", "mm", "FC from the right end: E (-1 = from the left)"),
          ("wfc", "10", "mm", "WFC: length of the two flat surfaces (-1 = none)"), ("wa", "10", "mm", "WFC: A from the left end"), ("we", "10", "mm", "WFC: E from the right end"),
          ("lfc", "2", "mm", "LFC: length of the set screw flat on the left step (-1 = none)"), ("la", "0", "mm", "LFC: A from the step end"),
          ("lfd", "1", "mm", "LFC flat depth (p.437: 1 for P up to 16, else 2)")]
PARAMS += [("taper_angle", str(THREAD_RULES["taper_angle"]), "deg", "S32 p.456 taper angle"), ("fine_m", "14", "mm", "short shaft MSC thread size, zero for coarse"), ("ext_m", "0", "mm", "external coarse thread selection"), ("B", "2", "mm", "effective external thread length"),
           ("ug", "1", "mm", "catalogue undercut length g"), ("mc", "30", "mm", "catalogue undercut diameter MC"),
           ("J", "1", "mm", "right taper length, catalogue angle 15 degrees"),
           ("rc", "-1", "mm", "first perpendicular-flat position"), ("ry", "-1", "mm", "second perpendicular-flat position"),
           ("rb", "6", "mm", "perpendicular-flat length b1"), ("rh", "1", "mm", "perpendicular-flat depth h")]
COLUMNS = [n for n, *_ in PARAMS]
DEFAULT = {n: ("0" if n in ("F", "T", "m_left", "m_right", "md", "lkc") else "-1" if n in ("sc", "sx", "wsc", "fc", "fa", "fe", "wfc", "wa", "we", "lfc", "la") else v)
           for n, v, *_ in PARAMS}
DEFAULT["fine_m"] = "0"; DEFAULT["ug"] = "0"; DEFAULT["J"] = "0"; DEFAULT["ext_m"] = "0"
DEFAULT["part_type"] = "E-PSFJ"; DEFAULT["xw"] = "0"; DEFAULT["lfd"] = "1"

def build(out: Path = HERE):
    pkg = out / PKG_NAME; (pkg / "tables").mkdir(parents=True, exist_ok=True)
    wd = Path(tempfile.mkdtemp(prefix="sfj-shaft-"))
    from runtime.parametric.capabilities import supports_thread_expression
    expression_threads = supports_thread_expression()
    cmds = []
    def add(c, **kw): cmds.append({"command": c, "params": kw})
    for n, e, u, c in PARAMS: add("parameters.add", name=n, expression=e, unit=u, comment=c)
    add("parameters.add", name="tl_depth", expression="m_left * (2 + md)", unit="mm", comment="left tap depth: M x 2 (MD: M x 3)")
    add("parameters.add", name="tr_depth", expression="m_right * 2", unit="mm", comment="right tap depth: N x 2")
    add("component.create", name="MISUMI shaft")
    add("solid.cylinder", diameter="D", height="L", base=[0, 0, 0], axis="X", operation="new", body_name="Shaft", name="Shaft")
    add("solid.cylinder", diameter="P", height="F", base=["-F", 0, 0], axis="X", operation="join", targets=["Shaft"], name="Left step")
    add("solid.cylinder", diameter="P", height="T", base=["L", 0, 0], axis="X", operation="join", targets=["Shaft"], name="Right step")
    holes = []                                  # (feature name, group, size)
    def steps(left, right):
        add("timeline.suppress", feature="Left step", suppressed=not left); add("timeline.suppress", feature="Right step", suppressed=not right)
    def group(tag, pos, depth, sz, left, right):
        steps(left, right)
        for m in ([None] if expression_threads else sz):
            nm = f"Tap {tag}" if expression_threads else f"Tap {tag} M{g(m)}"
            parameter = "m_left" if tag.startswith("L") else "m_right"
            thread = f"'M' + number(max({parameter}, 2 mm) / (1 mm), 0)" if expression_threads else f"M{g(m)}"
            add("solid.hole", position=pos, thread=thread, depth=depth, targets=["Shaft"], name=nm)
            add("timeline.suppress", feature=nm, suppressed=True)
            holes.append((nm, tag, m))
    fine_holes=[]
    steps(False,False)
    for m,pitch in [(8,1),(10,1.25),(12,1.5),(14,1.5)]:
        nm=f"Short MSC{m}"
        add("solid.hole", position=[0,0,0], thread=f"M{m}x{pitch:g}", depth="fine_m * 2", targets=["Shaft"], name=nm)
        add("timeline.suppress",feature=nm,suppressed=True)
        fine_holes.append((nm,m))
    group("L shaft", [0, 0, 0], "tl_depth", L_SHAFT, False, False)
    group("R shaft", ["L", 0, 0], "tr_depth", R_SHAFT, False, False)
    group("L step", ["-F", 0, 0], "tl_depth", L_STEP, True, False)
    group("R step", ["L + T", 0, 0], "tr_depth", R_STEP, False, True)
    steps(True, True)
    add("sketch.create",plane="XY",name="Undercut profile")
    add("sketch.line",points=[["-ug","mc / 2"],["0 mm","mc / 2"],["0 mm","P / 2 + 1 mm"],["-ug","P / 2 + 1 mm"]],closed=True)
    add("sketch.finish")
    add("solid.revolve",axis="x",operation="cut",targets=["Shaft"],name="Thread undercut")
    add("browser.visibility",items=["Undercut profile"],visible=False)
    external_threads=[]
    from vendors.misumi.sfj.shaft.src.threaded import PITCH
    for m in sorted(PITCH):
        nm=f"External M{g(m)}"
        add("parameters.change", changes={"P": f"{g(m)} mm", "mc": f"{g(m / 2)} mm"})
        add("solid.thread", face=[-2.5, m / 2, 0], designation=f"M{g(m)}", extent="length", length="B", **{"from": [-4,m / 2,0]}, name=nm)
        add("timeline.suppress",feature=nm,suppressed=True)
        external_threads.append((nm,m))
    add("parameters.change", changes={"P": "40 mm", "mc": "30 mm"})
    add("sketch.create",plane="XY",name="Taper profile")
    add("sketch.line",points=[["L - J","D / 2"],["L","D / 2"],["L","D / 2 - J * tan(taper_angle)"]],closed=True)
    add("sketch.finish")
    add("solid.revolve",axis="x",operation="cut",targets=["Shaft"],name="End taper")
    add("browser.visibility",items=["Taper profile"],visible=False)

    # flats: Python's solid.box cuts, with the options' parameters as expressions
    boxes = []                                  # (name, condition parameter)
    big = "(D + 2 mm)"
    def ybox(nm, x0, length, lo, w, cond, bigv=big):   # slab on the +/-Y side: corner y = lo, thickness w across Y, full height
        add("solid.box", length=length, width=w, height=bigv, corner=[x0, lo, f"-{bigv} / 2"], operation="cut", targets=["Shaft"], name=nm); boxes.append((nm, cond))
    def zbox(nm, x0, length, lo, w, cond, bigv=big):
        add("solid.box", length=length, width=bigv, height=w, corner=[x0, f"-{bigv} / 2", lo], operation="cut", targets=["Shaft"], name=nm); boxes.append((nm, cond))
    wsc_w = "(D / 2 + 1 mm - W / 2)"; fc_w = "(H + 1 mm)"; neg = "(-D / 2 - 1 mm)"; half = "(D / 2 - H)"
    ybox("SC a", "sc", "l1", "W / 2", wsc_w, "sc"); ybox("SC b", "sc", "l1", neg, wsc_w, "sc")
    zbox("SX a", "sc + l1 + sx", "l1", "W / 2", wsc_w, "sx"); zbox("SX b", "sc + l1 + sx", "l1", neg, wsc_w, "sx")
    ybox("WSC Y a", "wsc", "l1", "W / 2", wsc_w, "wsc"); ybox("WSC Y b", "wsc", "l1", neg, wsc_w, "wsc")
    zbox("WSC Z a", "wsc + l1 + xw", "l1", "W / 2", wsc_w, "wsc"); zbox("WSC Z b", "wsc + l1 + xw", "l1", neg, wsc_w, "wsc")
    ybox("FC from left", "fa", "fc", half, fc_w, "fa"); ybox("FC from right", "L - fe - fc", "fc", half, fc_w, "fe")
    ybox("WFC Y", "wa", "wfc", half, fc_w, "wfc"); zbox("WFC Z", "L - we - wfc", "wfc", half, fc_w, "wfc")
    lbig = "(P + 2 mm)"
    ybox("LFC", "-F + la", "lfc", "P / 2 - lfd", "(lfd + 1 mm)", "lfc", lbig)
    for parameter in ("rc", "ry"):
        ybox(parameter + " Y", parameter, "rb", "D / 2 - rh", "rh + 1 mm", parameter)
        zbox(parameter + " Z", parameter, "rb", "D / 2 - rh", "rh + 1 mm", parameter)

    res = run(cmds, save=wd / "stage1.sc")
    ids = {}
    for c, r in zip(cmds, res):
        nm = c["params"].get("name")
        if isinstance(r, dict) and r.get("feature") is not None and nm and c["command"].startswith("solid."): ids[nm] = r["feature"]
    # ---- configuration table: columns, one row per diameter, rules --------------------------------------------------------
    feats = [n for n,_ in fine_holes] + ["Thread undercut", "End taper"] + [n for n,_ in external_threads] + ["Left step", "Right step"] + [h[0] for h in holes] + [b[0] for b in boxes]
    cfg = [{"command": "config.configure", "params": {"params": COLUMNS, "features": feats}}]
    wr = {r["D"]: r for r in read_csv(DATA / "wrench.csv")}
    for D in Dlist:
        vals = {f"param:{n}": DEFAULT[n] for n in COLUMNS}
        vals["param:D"] = str(D); vals["param:P"] = str(D); vals["param:H"] = g(sh.flat_depth(D))
        if str(D) in wr: vals["param:W"] = wr[str(D)]["W"]; vals["param:l1"] = wr[str(D)]["l1"]
        for f in feats: vals[f"suppress:{f}"] = True
        cfg.append({"command": "config.row", "params": {"name": str(D), "values": vals}})
    rules = []
    def rule(rid, name, cond, eff): rules.append({"id": rid, "name": name, "condition": cond, "effect": eff})
    pc = lambda n, op, e: {"type": "parameter", "parameter": n, "operator": op, "expression": str(e)}
    always = {"type": "always"}
    rule("length-range", "Length 10 to 1500 mm (S8 p.432 spec table)", always, {"type": "parameter_range", "parameter": "L", "minimum": "10 mm", "maximum": "1500 mm"})
    rule("m_left-values", "Left thread M: none or a size of the tap tables (S8 p.433, S30 p.434-438)", always,
         {"type": "allow_parameter_values", "parameter": "m_left", "expressions": ["0 mm"] + [f"{g(m)} mm" for m in sorted(set(L_SHAFT) | set(L_STEP))]})
    rule("m_right-values", "Right thread N: none or a size of the tap tables (S30 p.435-438)", always,
         {"type": "allow_parameter_values", "parameter": "m_right", "expressions": ["0 mm"] + [f"{g(m)} mm" for m in sorted(set(R_SHAFT) | set(R_STEP))]})
    def onoff(nm, cond):
        rule(nm + "-on", nm + " on", cond, {"type": "drive_suppression", "feature": ids[nm], "value": False})
        rule(nm + "-off", nm + " off", {"type": "not", "condition": cond}, {"type": "drive_suppression", "feature": ids[nm], "value": True})
    onoff("Left step", pc("F", "gt", "0 mm")); onoff("Right step", pc("T", "gt", "0 mm"))
    onoff("Thread undercut", pc("ug", "gt", "0 mm"))
    onoff("End taper", pc("J", "gt", "0 mm"))
    for nm,m in fine_holes: onoff(nm, pc("fine_m", "eq", f"{g(m)} mm"))
    for nm,m in external_threads: onoff(nm, pc("ext_m", "eq", f"{g(m)} mm"))
    for nm, tag, m in holes:
        parameter = "m_left" if tag.startswith("L") else "m_right"
        end = pc(parameter, "gt", "0 mm") if expression_threads else pc(parameter, "eq", f"{g(m)} mm")
        stp = pc("F", "gt", "0 mm") if tag.startswith("L") else pc("T", "gt", "0 mm")
        onoff(nm, {"type": "all", "conditions": [end, stp if tag.endswith("step") else {"type": "not", "condition": stp}]})
    for nm, c in boxes: onoff(nm, pc(c, "ge", "0 mm"))
    from runtime.parametric import limit_rules
    cfg.append({"command": "config.rule", "params": {"rules": limit_rules(rules)}})
    cfg.append({"command": "config.activate", "params": {"row": "10"}})
    run(cfg, src=wd / "stage1.sc", save=pkg / f"{PKG_NAME}.sc")
    write_tables(pkg); write_toml(pkg)
    shutil.rmtree(wd, ignore_errors=True)
    package_files_json(pkg, out / "sfj-shaft.files.json")
    return ids

# Keep the resolver readable in source while respecting Workshop's 32 KiB limit.
# Tokenize strings before comments so comment markers inside messages are preserved.
RHAI_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|`(?:\\.|[^`\\])*`|//[^\n]*|\s+|[A-Za-z_0-9]+|==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|\.\.|.')


def write_script(pkg: Path):
    source = (HERE / "resolver.rhai.in").read_text()
    tokens = [t for t in RHAI_TOKEN.findall(source)
              if not t.isspace() and not t.startswith("//")]
    messages = {}
    output = []
    previous = ""
    for token in tokens:
        if token.startswith('"') and len(token) > 80:
            if token not in messages:
                messages[token] = str(len(messages))
            token = 'table("messages","' + messages[token] + '","text")'
        # Retain a separator whenever joining tokens would change their lexing.
        if previous and RHAI_TOKEN.findall(previous + token) != [previous, token]:
            output.append(" ")
        output.append(token)
        previous = token
    script = "".join(output) + "\n"
    if len(script.encode()) > 32 * 1024:
        raise ValueError("shaft resolver exceeds Workshop script limit")
    (pkg / "generator.rhai").write_text(script)
    with (pkg / "tables/messages.csv").open("w", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["id", "text"])
        writer.writerows((key, json.loads(value)) for value, key in messages.items())


def write_tables(pkg: Path):
    t = pkg / "tables"
    write_script(pkg)
    for f in ("short_fine", "threaded", "thread_pitch", "thread_rules", "tap_short", "params", "types", "diameters", "tap", "tap_jc", "tap_jz", "tap_jw", "stepped_pg", "stepped_ph", "wrench"):
        shutil.copy(DATA / f"{f}.csv", t / f"{f}.csv")
    # derived rows the script reads (the lists of sizes and the catalogue page of each family), generated from the tables above
    rows = [["d_list", "|".join(str(d) for d in Dlist), "", "S8", "p.432 spec table", "labelled"]]
    for f in ("tap_short", "tap", "tap_jc", "tap_jz", "tap_jw", "stepped_pg", "stepped_ph"):
        rows.append([f"keys_{f}", "|".join(r["D"] for r in read_csv(DATA / f"{f}.csv")), "", "S31" if f == "tap_short" else "S8;S30", "p.460" if f == "tap_short" else f"p.433-438 {f}", "labelled"])
    for fam, page in {**sh.FAM_PAGE, "AN":449,"AS":450,"AFS":451,"AD":452,"AZ":453,"AFD":454,"AFZ":455,"AQ":458,"TN":457}.items():
        rows.append([f"page_{fam}", str(page), "", "S31" if fam == "AT" else "S32" if fam in ("AN","AS","AFS","AD","AZ","AFD","AFZ","AQ","TN") else "S8;S30", f"p.{page}", "labelled"])
    with open(t / "params.csv", "a", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)

TEMPLATES = [r"E\-{type}{d: int 0..99}\-{length: decimal 0..999999}[{opts: rest}]",
             r"E\-{unknown_type}{unknown_d: int 0..99}\-{length: decimal 0..999999}[{opts: rest}]",
             "{raw}"]

def write_toml(pkg: Path):
    types = read_csv(DATA / "types.csv")
    type_names = [r["type"][2:] for r in types]
    type_names += [r["type"][2:] + "T" for r in types if r["family"] == "straight"]
    lines = ['format = "solidcraft-generator/2"', f'id = "{PKG_NAME}"', 'name = "MISUMI Economy Series linear shafts (E- prefix): plain, tapped, stepped, flats"', 'license = "CC0-1.0"',
             f'model = "{PKG_NAME}.sc"', "", "[parameters]", 'part_type = { type = "text", min = 1, max = 128, default = "E-PSFJ" }',
             'd = { type = "int", min = 0, max = 99 }', 'length = { type = "decimal", min = 10, max = 1500, step = 0.1, unit = "mm" }', "",
             "# one template for the ordering code, a catch-all behind it so that the script gives the 'expected ...' refusal of the Python generator"]
    for p in TEMPLATES: lines += ["[[template]]", f"pattern = '{p}'", ""]
    for r in read_csv(DATA / "diameters.csv"):
        lines += [f'[rows."{r["D"]}"]', f'source = "MISUMI Economy Series catalogue 2025 (sources.toml S8), {r["page"]}"', f'page = "{r["page"]}"', 'status = "needs_review"',
                  'note = "diameter row: g7 / f8 limits, flat depth and wrench flat of this D; the options are parameters"', ""]
    from runtime.parametric.manifest import write_manifest
    write_manifest((pkg / "generator.toml"), "\n".join(lines), {'unknown_type': {'type': 'text', 'min': 1, 'max': 128, 'escape': '[A-Z]'}, 'type': {'type': 'choice', 'values': type_names}, 'raw': {'type': 'text', 'min': 1, 'max': 128, 'escape': '[A-Za-z0-9._ /-]'}})

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(HERE)); ap.add_argument("--metadata-only", action="store_true"); a = ap.parse_args()
    if a.metadata_only:
        pkg = Path(a.out) / PKG_NAME; (pkg / "tables").mkdir(parents=True, exist_ok=True)
        write_tables(pkg); write_toml(pkg); sys.exit(0)
    ids = build(Path(a.out)); print(f"built {PKG_NAME}.sc with {len(ids)} named features")
