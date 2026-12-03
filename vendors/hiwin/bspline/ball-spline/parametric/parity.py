#!/usr/bin/env python3
"""Targeted Rhai/Python parser parity, no SolidCraft needed."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime import registry, fieldtemplate
from runtime.parametric import rhai
G = registry.Generator(HERE.parent)
PKG = HERE / "ball-spline"
T = fieldtemplate.load(PKG)


def check(code):
    try:
        s, _ = G.build(code)
        expected = None
    except ValueError as ex:
        expected = str(ex)
    matched = T.match(code.upper())
    assert matched is not None, code
    result = rhai(PKG, "resolve", matched[1])
    if expected is not None:
        assert not result.get("ok"), (code, "accepted")
        assert result["message"] == expected, (code, result["message"], expected)
    else:
        assert result.get("ok"), (code, result)
        r = result["value"]
        p = r["properties"]
        assert p["description"] == s.description, code
        assert p["part_number"] == s.code, code
        assert r["configuration"] == f"{s.kind}-{s.size}-{s.count}-{s.accuracy}", code
        assert r["parameters"] == dict(shaft_length=f"{s.length} mm", groove_length=f"{s.groove} mm"), code
        inverse = rhai(PKG, "fields", r["configuration"], r["parameters"])
        assert inverse.get("ok"), (code, inverse)
        printed = T.print(inverse["value"])
        rebuilt, _ = G.build(printed)
        assert (rebuilt.kind, rebuilt.size, rebuilt.count, rebuilt.groove, rebuilt.length, rebuilt.accuracy) == (s.kind, s.size, s.count, s.groove, s.length, s.accuracy), (code, printed)


if __name__ == "__main__":
    codes = [c.code for c in G.codes()]
    codes += [f"SP-{size}-{count}{kind}-1000-1000-{grade}-S" for size in (13,16,20,25,32)
              for count in range(1,5) for kind in ("RS","FS") for grade in ("C","H","P")]
    for code in codes:
        check(code)
    print(f"PASS {len(codes)} Rhai/Python comparisons")
