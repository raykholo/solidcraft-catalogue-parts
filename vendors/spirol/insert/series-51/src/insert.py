"""Catalogue-only SPIROL insert lookup and native command builder."""
from dataclasses import dataclass
from pathlib import Path
import re
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parents[1] / "data"
ROWS = {r["code"]: r for r in read_csv(DATA / "sizes.csv")}
class CodeError(ValueError): pass
@dataclass
class Part:
    code: str
    row: dict
    @property
    def description(self):
        r=self.row
        return (f"SPIROL {self.code}; hole_d={r['hole_d']} mm; hole_depth={r['hole_depth']} mm minimum; "
                f"hole_end_d={r['hole_end_d']} mm; hole_taper={r['hole_taper']} degrees included. "
                "Catalogue hole recommendation; review plastic and filler selection with SPIROL. "
                f"cb_d_min={r['cb_d_min']} mm; cb_d_max={r['cb_d_max']} mm; "
                f"cb_depth_min={r['cb_depth_min']} mm; cb_depth_mean={r['cb_depth_mean']} mm; "
                f"boss_d_optimum_low={r['boss_d_optimum_low']} mm; boss_d_optimum_high={r['boss_d_optimum_high']} mm. "
                "External retention detail, band positions and bore (appearance, approximate).")
    @property
    def material(self): return "Brass" if self.code.endswith("EK") else "Aluminium 2024"
def parse(code):
    code=re.sub(r"\s+", "", code).upper()
    if code not in ROWS:
        raise CodeError('SPIROL catalogue rule: Series 51 offers only the listed thread/length combinations, material A or E and plain finish K; no S/L suffix')
    return Part(code, ROWS[code])
def commands(b, parametric=False):
    r=b.row
    names=("A","P","L","H","T","bore","hole_d","hole_depth","hole_end_d","hole_taper","cb_d_min","cb_d_max","cb_depth_min","cb_depth_mean","boss_d_optimum_low","boss_d_optimum_high")
    c=[]
    def add(command, **params): c.append(dict(command=command,params=params))
    for n in names: add("parameters.add",name=n,expression=str(r[n]),unit="" if n=="hole_taper" else "mm")
    add("component.create",name=b.code)
    # The axial band positions are illustrative fractions, not guaranteed dimensions.
    if r['series']=='14':
        pts=[[0,"bore / 2"],["L","bore / 2"],["L","P / 2"],[0,"A / 2"]]
    else:
        pts=[[0,"bore / 2"],["L","bore / 2"],["L","P / 2"],["L * 0.85","P / 2"],["L * 0.85","A / 2"],["L * 0.55","A / 2"],["L * 0.55","P / 2"],["L * 0.45","P / 2"],["L * 0.45","A / 2"],[0,"A / 2"]]
    if float(r['H']): pts[-1:]=[["T","A / 2"],["T","H / 2"],[0,"H / 2"]]
    add("sketch.create",plane="XY",name="Insert profile (appearance, approximate)")
    add("sketch.line",points=pts,closed=True)
    add("sketch.finish")
    add("solid.revolve",axis="x",name="Insert",body_name=b.code)
    add("solid.thread",face=[float(r['L'])/2,float(r['bore'])/2,0],designation=r['designation'],extent="length",length="L",name="Internal cosmetic thread",**{"from":[0,0,0]})
    add("component.metadata.set",component=b.code,part_number=b.code,description=b.description,material=b.material)
    add("document.metadata.set",values={"part_number":b.code,"description":b.description})
    return c
def parse_build(code):
    b=parse(code)
    return b,commands(b)
