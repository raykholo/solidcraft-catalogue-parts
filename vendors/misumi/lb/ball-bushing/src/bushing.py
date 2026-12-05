"""Non-circulating ball bushings, catalogue pages 482-483 (04-097/098)."""
from __future__ import annotations
import math, re
from dataclasses import dataclass, field
from pathlib import Path
from runtime.table import read_csv, num
class CodeError(ValueError):
    pass
TABLE = {(r['shape'], int(r['dr'])): {k: num(v) if k not in ('shape','source','page','status') else v for k,v in r.items()}
         for r in read_csv(Path(__file__).resolve().parent.parent/'data/dimensions.csv')}
TYPES = {'E-LBB': 'straight', 'E-LBBF': 'round', 'E-LBBK': 'square', 'E-LBBH': 'compact'}
INVALID = 'Expected E-LBB, E-LBBF, E-LBBK or E-LBBH followed by a catalogue bore and optional L (double); no UU, plating or opposite-counterbore options are offered'
SIZE = 'Bore size is not offered for this ball-bushing family'
@dataclass
class Bushing:
    code: str
    type: str
    family: str            # straight | round | square
    series: str            # short | medium | long
    dr: int
    D: float
    D_tol: float           # lower deviation (upper is 0)
    L: float
    L_tol: tuple           # (upper, lower)
    dr_tol: tuple          # (upper, lower)
    plated: bool = False
    double: bool = False
    counterbore: str = "-"
    layout: str = "standard"        # standard | pilot | center (where the flange sits along the barrel)
    x0: float = 0.0                 # x of the flange face nearest the start of the barrel (the distance l for pilot / centre)
    page: str = ""                  # catalogue page of the table the row came from (new series; the first series derive it)
    grooves: dict | None = None     # B, B_tol, W, D1
    flange: dict | None = None      # H, T, d, d1, t, pcd, W
    notes: list = field(default_factory=list)

    @property
    def description(self):
        r = TABLE[(self.family, self.dr)]
        suffix = 'double' if self.double else 'single'
        return (f"MISUMI Economy non-circulating ball bushing {self.code}; D {self.D:g} mm (0/{self.D_tol:+.3f}), "
                f"bore {self.dr} mm (0/{self.dr_tol[1]:+.3f}), L {self.L:g} mm (+/-{self.L_tol[0]:g}); "
                f"maximum stroke {r['stroke_'+suffix]:g} mm; {r['balls_'+suffix]:g} rows of balls; "
                f"retainer length {r['ell_'+suffix]:g} mm (not drawn). Balls, retainer and seals (appearance, approximate): not drawn. "
                "Case equivalent to SUJ2, 58HRC~, electroless nickel plated. Use within maximum stroke.")

def parse(code):
    m = re.fullmatch(r'(E-LBB[FKH]?)([1-9][0-9]?)(L?)', code.strip().upper())
    if not m: raise CodeError(INVALID)
    typ, ds, suf = m.groups(); dr = int(ds); fam = TYPES[typ]
    r = TABLE.get((fam, dr))
    if r is None: raise CodeError(SIZE)
    fl = None
    if fam != 'straight':
        fl = {k:r[k] for k in ('H','T','d','d1','t')}
        if fam == 'compact': fl.update({k:r[k] for k in ('A','F','width')})
        else:
            fl['pcd'] = r['pcd']
            if fam == 'square': fl['W'] = r['sq_w']
    return Bushing(typ+ds+suf, typ, fam, 'ball', dr, r['D'], r['D_tol'], r['L'],
                   (r['L_tol'], -r['L_tol']), (0,r['dr_tol']), plated=True, double=bool(suf),
                   counterbore='opposite' if fl else '-', page=r['page'], flange=fl,
                   grooves={k:r[k] for k in ('B','B_tol','W','D1')} if fam=='straight' else None)

def hole_centres(b: Bushing):
    """(y, z) of the mounting holes: on the P.C.D. for round and square flanges; for the compact flange A apart along Z (the long
    axis of H) and, from dr 16, F apart along Y."""
    f = b.flange
    if b.family == "compact":
        a = f["A"] / 2
        if f.get("F"):
            e = f["F"] / 2
            return [(e, a), (-e, a), (-e, -a), (e, -a)]
        return [(0, a), (0, -a)]
    r = f["pcd"] / 2
    return [(r, 0), (0, r), (-r, 0), (0, -r)]

def groove_spans(b: Bushing):
    """x ranges of the two ring grooves: W wide, B apart (clear distance between them), centred on the length."""
    g = b.grooves
    a1 = (b.L - g["B"]) / 2
    a2 = (b.L + g["B"]) / 2
    return (a1 - g["W"], a1), (a2, a2 + g["W"])

def cb_face_x(b: Bushing) -> float:
    """x of the flange face that carries the counterbores: the barrel side (x0 + T) as standard, the other face (x0) for Z."""
    return b.x0 if b.counterbore == "opposite" else b.x0 + b.flange["T"]

def commands(b: Bushing) -> list[dict]:
    cmds: list[dict] = []
    def add(c, **p): cmds.append({"command": c, "params": p})
    D, L, R = b.D, b.L, b.D / 2
    add("component.create", name=b.code)
    pts = [[0, 0], [L, 0], [L, R]]
    if b.grooves:
        (g1s, g1e), (g2s, g2e) = groove_spans(b)
        r1 = b.grooves["D1"] / 2
        pts += [[g2e, R], [g2e, r1], [g2s, r1], [g2s, R], [g1e, R], [g1e, r1], [g1s, r1], [g1s, R]]
    if b.family == "round":
        f = b.flange
        x0 = b.x0
        pts += [[x0 + f["T"], R], [x0 + f["T"], f["H"] / 2], [x0, f["H"] / 2]]
        if x0 > 0:
            pts += [[x0, R], [0, R]]
    else:
        pts += [[0, R]]
    add("sketch.create", plane="XY", name="Profile")
    add("sketch.line", points=pts, closed=True)
    add("sketch.finish")
    add("solid.revolve", axis="x", name="Body", body_name=b.code)
    flange_plane = "YZ" if b.x0 == 0 else {"origin": [b.x0, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}
    if b.family == "compact":
        f = b.flange
        e, Rh = f["width"] / 2, f["H"] / 2          # flats e from the axis along Y, circle H clipping the ends along Z
        s = math.sqrt(Rh * Rh - e * e)
        add("sketch.create", plane=flange_plane, name="Flange")
        add("sketch.line", points=[[e, -s], [e, s]])
        add("sketch.arc.three_point", start=[e, s], through=[0, Rh], end=[-e, s])
        add("sketch.line", points=[[-e, s], [-e, -s]])
        add("sketch.arc.three_point", start=[-e, -s], through=[0, -Rh], end=[e, -s])
        add("sketch.finish")
        add("solid.extrude", distance=f["T"], operation="join", targets=[b.code], name="Compact flange")
    if b.family == "square":
        f = b.flange
        a = f["W"] / math.sqrt(2)           # the square stands on its corner: vertices on the axes, clipped by the circle H
        Rh = f["H"] / 2
        s = math.sqrt(2 * Rh * Rh - a * a)
        py, pz = (a + s) / 2, (a - s) / 2
        add("sketch.create", plane=flange_plane, name="Flange")
        for p, q in [((py, -pz), (pz, -py)), ((-pz, -py), (-py, -pz)), ((-py, pz), (-pz, py)), ((pz, py), (py, pz))]:
            add("sketch.line", points=[list(p), list(q)])
        for p, t, q in [((py, pz), (Rh, 0), (py, -pz)), ((pz, -py), (0, -Rh), (-pz, -py)), ((-py, -pz), (-Rh, 0), (-py, pz)),
                        ((-pz, py), (0, Rh), (pz, py))]:
            add("sketch.arc.three_point", start=list(p), through=list(t), end=list(q))
        add("sketch.finish")
        add("solid.extrude", distance=f["T"], operation="join", targets=[b.code], name="Square flange")
    add("solid.cylinder", diameter=b.dr, height=L + 2, base=[-1, 0, 0], axis="X", operation="cut", targets=[b.code], name="Bore")
    if b.flange:
        f = b.flange
        x = cb_face_x(b)
        for i, (y, z) in enumerate(hole_centres(b)):
            add("solid.hole", position=[x, y, z], diameter=f["d"], type="counterbore", cb_diameter=f["d1"], cb_depth=f["t"],
                depth=f["T"], targets=[b.code], name=f"Mounting hole {i + 1}")
    add("component.metadata.set", component=b.code, part_number=b.code, description=b.description,
        material="Case equivalent to SUJ2, 58HRC~" + ("; electroless nickel plating" if b.plated else ""))
    add("document.metadata.set", values={"part_number": b.code, "description": b.description})
    return cmds

def parse_build(code: str):
    b = parse(code)
    return b, commands(b)
