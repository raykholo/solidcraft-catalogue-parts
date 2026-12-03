#!/usr/bin/env python3
"""Run the unchanged shared measurement/spec/verdict harness."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4]))
from runtime.parametric.harness import Harness, main, table_row
from runtime.parametric import cli
from runtime.sc import slug

PKG = HERE / "ball-spline"


def support_from(h, res, code):
    p = res["properties"]
    return h.gen.module("spline").Spline(p["part_number"], p["size"], p["count"], p["kind"],
        p["groove"], p["length"], p["accuracy"], table_row(PKG, "nuts", p["size"]))


class SplineHarness(Harness):
    def insert(self, code, res, out, tag):
        # Configure a private model copy before insertion: no insert-time free
        # parameter support is assumed and the shared verdict remains unchanged.
        copy = Path(out) / (slug(tag) + ".configured.sc")
        values = {"param:" + k: v for k, v in res["parameters"].items()}
        cmds = [{"command": "config.row", "params": {"name": "Resolved", "from": res["configuration"], "values": values}},
                {"command": "config.activate", "params": {"row": "Resolved"}}]
        _, error = cli(cmds, src=self.model, save=copy)
        if error:
            return None, str(error)
        original = self.model
        self.model = copy
        try:
            resolved = dict(res, configuration="Resolved", parameters={})
            return super().insert(code, resolved, out, tag)
        finally:
            self.model = original


if __name__ == "__main__":
    rebuild = [("SP-13-RS-1000-1000-C-S", "SP-32-4FS-1000-1000-P-S")]
    sweep = [f"SP-{size}-{count}{kind}-1000-1000-{grade}-S" for size in (13,16,20,25,32)
             for kind in ("RS","FS") for count in range(1,5) for grade in ("C","H","P")]
    h = SplineHarness(HERE.parent, PKG, "ball-spline.sc", support_from, [], rebuild, [], extra_valid=sweep)
    main(h, "hiwin.bspline.ball-spline", [])
