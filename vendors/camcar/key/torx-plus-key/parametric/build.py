#!/usr/bin/env python3
"""One native design with suppressed key and bit alternatives."""
from pathlib import Path
import argparse
import csv
import importlib.util
import os
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
PKG = HERE / HERE.parent.name
sys.path.insert(0, str(ROOT))
from runtime.parametric.build import Spec, Unit, Row, run
from runtime.parametric import build as shared

module_spec = importlib.util.spec_from_file_location("catalogue_key", HERE.parent / "src/key.py")
k = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(k)
NAMES = ("w", "a", "b", "arm", "length", "radius", "bit")


def spec():
    parts = [k.parse(code) for code in k.TABLE]
    units = []
    branches = {}
    for bit in (0, 1):
        part = next(p for p in parts if p.bit == bit)
        commands = k.commands(part, parametric=True)[1:]
        names = [c["params"]["name"] for c in commands
                 if c["command"] == "sketch.create" or c["command"].startswith("solid.")]
        branches[bit] = names
        units.append(Unit(commands, names, temp=True))

    def rules(ids):
        result = []
        for bit, names in branches.items():
            for i, name in enumerate(names):
                for off in (False, True):
                    result.append(dict(
                        id=f"branch{bit}_{i}_{int(off)}", name=f"{name} suppressed {off}",
                        condition=dict(type="parameter", parameter="bit", operator="ne" if off else "eq", expression=str(bit)),
                        effect=dict(type="drive_suppression", feature=ids[name], value=off)))
        return result

    first = parts[0]
    return Spec(name="model", component="Key",
                params=[(n, getattr(first, n), "" if n == "bit" else "mm", "Catalogue configuration") for n in NAMES],
                derived=[], units=units,
                rows={p.code: Row({n: getattr(p, n) for n in NAMES}, set(branches[1-int(p.bit)])) for p in parts},
                rules=rules)


def write_package(pkg):
    (pkg / "tables").mkdir(parents=True, exist_ok=True)
    for source in (HERE.parent / "data").glob("*.csv"):
        with source.open(newline="") as f:
            reader = csv.DictReader(f)
            fields = reader.fieldnames
            rows = list(reader)
        for row in rows:
            row["status"] = "needs_review"
        if source.name == "sizes.csv":
            # A package table is keyed by its first column, and a size is
            # listed once for inch and once for metric (S1 / S2).
            fields = ["key", *fields]
            for row in rows:
                row["key"] = ("I-" if row["units"] == "inch" else "M-") + row["size"].replace("/", "_")
        with (pkg / "tables" / source.name).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    (pkg / "generator.toml").write_text(
        'format = "solidcraft-generator/2"\nid = "' + HERE.parent.name +
        '"\nname = "Camcar keys"\nlicense = "CC0-1.0"\nmodel = "model.sc"\n'
        '[parameters]\ncode = { type = "text", min = 1, max = 80, escape = "[A-Za-z0-9._-]" }\n'
        '[[template]]\npattern = "{code}"\n')
    (pkg / "generator.rhai").write_text(
        'fn resolve(fields) { let code = fields.code.to_upper(); '
        'let row = table("configurations", code); '
        'if row == () { return refuse("invalid", "No dimensioned catalogue size and series for " + code); } '
        '#{configuration: code, parameters: #{}} }\n'
        'fn code(fields) { fields.code.to_upper() }\n')


def build(pkg=None):
    pkg = PKG if pkg is None else Path(pkg)
    write_package(pkg)
    shared.build_model(spec(), pkg, os.environ.get('SC_CLI', 'solidcraft-cli'), lambda *a, **k: run(*a, **k))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--tables-only", action="store_true")
    parser.add_argument("--out", type=Path, default=PKG)
    args = parser.parse_args()
    PKG = args.out
    if args.tables_only:
        write_package(PKG)
    else:
        build()
