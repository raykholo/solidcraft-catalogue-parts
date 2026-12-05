"""Fixed-length Economy retaining-ring pins, catalogue printed page 10-005."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parent.parent / 'data'
ROWS = {r['code']: {k: num(v) for k, v in r.items()} for r in read_csv(DATA / 'sizes.csv')}

class CodeError(ValueError):
    """Unsupported catalogue combination."""

@dataclass
class Pin:
    code: str
    dims: dict

    @property
    def description(self):
        r = self.dims
        return (f"MISUMI {r['type']} retaining-ring pivot pin; D={r['D']:g}, L={r['L']:g}; "
                f"D tolerance {r['upper']:+.2f}/{r['lower']:+.2f} mm; "
                f"L tolerance +{r['L_upper']:g}/0 mm. S45C equivalent; black oxide film. "
                "Retaining rings not supplied. End chamfers and shoulder relief omitted (appearance, approximate).")


def parse(code):
    code = code.strip().upper()
    if code not in ROWS:
        raise CodeError('Unsupported pin code: select a catalogue type, diameter and fixed length; alterations are not offered')
    return Pin(code, ROWS[code])


def profile(r):
    D,L,m,N,d,T,H = (r[k] for k in ('D','L','m','N','d','T','H'))
    if T:
        return [[-T,0],[L+N,0],[L+N,D/2],[L+m,D/2],[L+m,d/2],[L,d/2],[L,D/2],[0,D/2],[0,H/2],[-T,H/2]]
    return [[-N,0],[L+N,0],[L+N,D/2],[L+m,D/2],[L+m,d/2],[L,d/2],[L,D/2],[0,D/2],[0,d/2],[-m,d/2],[-m,D/2],[-N,D/2]]


def commands(s):
    return [
        {'command':'component.create','params':{'name':s.code}},
        {'command':'sketch.create','params':{'plane':'XY','name':'Catalogue profile'}},
        {'command':'sketch.line','params':{'points':profile(s.dims),'closed':True}},
        {'command':'sketch.finish','params':{}},
        {'command':'solid.revolve','params':{'axis':'x','name':'Pin','body_name':s.code}},
        {'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description,'material':'S45C equivalent; black oxide film'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}},
    ]


def parse_build(code):
    s = parse(code)
    return s, commands(s)
