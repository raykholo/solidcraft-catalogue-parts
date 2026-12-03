"""Catalogue-driven unshrunk capped heat-shrink tubes."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parents[1] / "data"
ROWS = {r["size"]: {k: num(v) for k, v in r.items()} for r in read_csv(DATA / "capped.csv")}
OPEN = {r["code"]: {k: num(v) for k, v in r.items()} for r in read_csv(DATA / "open.csv")}
MESSAGE = "Unsupported heat-shrink code, size, colour or option; use a listed catalogue code. Cut length is a model input, not an ordering suffix."

@dataclass
class Part:
    code: str
    row: dict
    length_mm: float = 100.0

    @property
    def description(self):
        r = self.row
        if "family" in r:
            return (f"MISUMI {self.code}; before shrinkage ID D ({r['D_kind']}) {r['D']:g} +/-{r['D_tol']:g} mm, "
                    f"wall H {r['T']:g} +/-{r['T_tol']:g} mm; recovered ID d ({r['d_kind']}) {r['d']:g} mm, "
                    f"wall h {r['t']:g} +/-{r['t_tol']:g} mm; packing {r['packing_m']:g} m/roll. "
                    "Zero tolerance means unspecified. Cut length is a model input. Colour and adhesive layer (appearance, approximate).")
        return (f"MISUMI {self.code}, capped thick wall 3:1; before shrinkage "
                f"ID D {r['D']:g} +/-{r['D_tol']:g} mm, wall T {r['T']:g} +/-{r['T_tol']:g} mm, "
                f"inner length l {r['l']:g} +/-{r['l_tol']:g} mm, total L {r['L']:g} +/-{r['L_tol']:g} mm; "
                f"recovered ID d <= {r['d_max']:g} mm, wall t {r['t']:g} +/-{r['t_tol']:g} mm. "
                "Cap contour (appearance, approximate): flat ended. Adhesive layer (appearance, approximate): not drawn separately.")

def parse(code, length_mm=100.0):
    s = code.strip().upper()
    if s in OPEN:
        import math
        length_mm = float(length_mm)
        if not math.isfinite(length_mm) or length_mm <= 0:
            raise ValueError("Cut length must be finite and positive in mm.")
        return Part(s, OPEN[s], length_mm)
    for key, row in ROWS.items():
        if s == "MTUBE-GAP-" + key:
            return Part(s, row)
    raise ValueError(MESSAGE)

def commands(p):
    r = p.row
    def cmd(c, **params):
        return {"command": c, "params": params}
    if "family" in r:
        return [
            cmd("component.create", name=p.code),
            cmd("solid.cylinder", diameter=r["D"] + 2*r["T"], height=p.length_mm, axis="X", name="Tube", body_name=p.code),
            cmd("solid.cylinder", diameter=r["D"], height=p.length_mm, axis="X", operation="cut", targets=[p.code], name="Through bore"),
            cmd("component.metadata.set", component=p.code, part_number=p.code, description=p.description, material=r["material"]),
            cmd("document.metadata.set", values={"part_number": p.code, "description": p.description}),
        ]
    return [
        cmd("component.create", name=p.code),
        cmd("solid.cylinder", diameter=r["D"] + 2*r["T"], height=r["L"], axis="X", name="Tube", body_name=p.code),
        cmd("solid.cylinder", diameter=r["D"], height=r["l"], axis="X", operation="cut", targets=[p.code], name="Blind bore"),
        cmd("component.metadata.set", component=p.code, part_number=p.code, description=p.description, material="Polyolefin; hot melt adhesive"),
        cmd("document.metadata.set", values={"part_number": p.code, "description": p.description}),
    ]

def parse_build(code, length_mm=100.0):
    p = parse(code, length_mm)
    return p, commands(p)
