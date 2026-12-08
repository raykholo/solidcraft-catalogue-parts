#!/usr/bin/env python3
"""Build one parametric model and 120 size/type/count/accuracy configuration rows."""
import argparse
import shutil
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime import registry
from runtime.table import read_csv
from runtime.parametric import kit
from runtime.parametric.manifest import write_manifest
G = registry.Generator(HERE.parent)
S = G.module("spline")
PKG = HERE / "ball-spline"
MODEL = "ball-spline.sc"
NAMES = dict(size="shaft_d", D="nut_d", L="nut_l", b="key_b", t="key_t", l0="key_l", F="flange_d", Z1="flange_t", W="bolt_circle", m1="hole_d", m2="cb_d", t1="cb_t", hole_phase_deg="hole_phase")
DEFAULT_LENGTH = read_csv(HERE.parent / "data/params.csv")[0]["value"]
COLUMNS = list(NAMES.values()) + ["shaft_length", "groove_length", "nut_count"]


def values(row, count):
    return {NAMES[k]: str(row[k]) for k in NAMES} | dict(shaft_length=DEFAULT_LENGTH, groove_length=DEFAULT_LENGTH, nut_count=str(count))


def feature_sets():
    return {(kind, i): [c["params"]["name"] for c in S.nut_commands(kind, i,
            f"(shaft_length-nut_count*nut_l)/2+{i}*nut_l", NAMES)
            if c["command"] == "sketch.create" or c["command"].startswith("solid.")]
            for kind in ("RS", "FS") for i in range(4)}


def write_package():
    (PKG / "tables").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE.parent / "data/nuts.csv", PKG / "tables/nuts.csv")
    text = '''format = "solidcraft-generator/2"
id = "ball-spline"
name = "HIWIN RS and FS linear ball splines"
license = "CC0-1.0"
model = "ball-spline.sc"
[parameters]
shaft_length = { type = "int", min = 1, max = 999999999999, unit = "mm" }
groove_length = { type = "int", min = 1, max = 999999999999, unit = "mm" }
kind = { type = "choice", values = ["RS", "FS"] }
accuracy = { type = "choice", values = ["C", "H", "P"] }
[[template]]
pattern = 'SP\\-{size}\\-{count}{kind: RS|FS}\\-{groove}\\-{length}\\-{accuracy: C|H|P}[\\-S:solid]'
[[template]]
pattern = 'SP\\-{size}\\-{kind: RS|FS}\\-{groove}\\-{length}\\-{accuracy: C|H|P}[\\-S:solid]'
[[template]]
pattern = '{raw}'
'''
    for size in S.NUTS:
        for kind in ("RS", "FS"):
            for count in range(1, 5):
                for grade in ("C", "H", "P"):
                    text += f'\n[rows."{kind}-{size}-{count}-{grade}"]\nsource = "S1"\npage = "p.25"\nstatus = "needs_review"\n'
    digits = lambda maximum: dict(type="text", min=1, max=maximum, escape="[0-9]")
    write_manifest(PKG / "generator.toml", text, dict(size=digits(2), count=digits(8), groove=digits(12), length=digits(12),
        raw=dict(type="text", min=1, max=128, escape="[ -~]")))


def build():
    c = []
    def add(cmd, **p): c.append({"command": cmd, "params": p})
    for name, value in values(S.NUTS[13], 4).items():
        add("parameters.add", name=name, expression=value, unit="" if name == "nut_count" else "deg" if name == "hole_phase" else "mm")
    add("component.create", name="Ball spline")
    features = feature_sets()
    for kind in ("RS", "FS"):
        for i in range(4):
            c += S.nut_commands(kind, i, f"(shaft_length-nut_count*nut_l)/2+{i}*nut_l", NAMES)
            add("timeline.suppress", features=features[kind, i], suppressed=True)
    add("solid.cylinder", diameter="shaft_d", height="shaft_length", base=[0, 0, 0], axis="X", operation="new",
        name="Shaft envelope; tracks (appearance, approximate)", body_name="Shaft")
    rows = []
    all_features = [n for names in features.values() for n in names]
    for size, row in S.NUTS.items():
        for kind in ("RS", "FS"):
            for count in range(1, 5):
                live = {n for i in range(count) for n in features[kind, i]}
                v = {f"param:{n}": x + ("" if n == "nut_count" else " deg" if n == "hole_phase" else " mm") for n, x in values(row, count).items()}
                v.update({f"suppress:{n}": n not in live for n in all_features})
                for grade in ("C", "H", "P"):
                    rows.append((f"{kind}-{size}-{count}-{grade}", v))
    def rules(ids):
        return [{"id": "positive-length", "name": "Positive total shaft length", "condition": {"type": "parameter", "parameter": "shaft_length", "operator": "eq", "expression": "shaft_length"},
                 "effect": {"type": "parameter_range", "parameter": "shaft_length", "minimum": "nut_count*nut_l", "maximum": "999999999999 mm"}},
                {"id": "groove-fit", "name": "Nuts fit within the straight-groove region", "condition": {"type": "parameter", "parameter": "shaft_length", "operator": "eq", "expression": "shaft_length"},
                 "effect": {"type": "parameter_range", "parameter": "groove_length", "minimum": "nut_count*nut_l", "maximum": "shaft_length"}}]
    kit.build_model(PKG, MODEL, c, COLUMNS, all_features, rows, rules, "FS-13-1-C")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--package-only", action="store_true"); a = ap.parse_args()
    write_package()
    if not a.package_only:
        build()
