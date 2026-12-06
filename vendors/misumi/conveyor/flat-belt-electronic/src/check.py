"""Check catalogue dimensions, independently of the chosen storage layout."""
import math
from runtime.check import Rows, run_measure, cyl_groups
from runtime.sc import slug

def check(s, sc, out):
    measured = run_measure(sc, [{'command':'inspect.measure','params':{}}, {'command':'model.faces','params':{'body':'Belt'}}], out, slug(s.code))
    bodies = measured[0]['bodies']; faces = measured[1]['faces']; r = Rows(); src = 'S1 11-083'
    r.eq('one closed belt', 1, sum(bool(b['closed']) for b in bodies), src)
    if not bodies: return r
    bb = bodies[0]['bbox']
    r.num('width W', s.W, bb['max'][2]-bb['min'][2], .005, src)
    radii = sorted(cyl_groups(faces))
    r.eq('inner and outer surfaces', 2, len(radii), src)
    if len(radii) == 2:
        r.num('inner circumference L (mm)', float(s.L)*1000, 2*math.pi*radii[0], .02, src)
        r.num('thickness', s.thickness, radii[1]-radii[0], .003, src)
    # Volume derives only from circumference, thickness and width, not an assumed diameter.
    volume = (float(s.L)*1000*s.thickness + math.pi*s.thickness**2)*s.W
    r.num('material volume', volume, measured[0].get('total', {}).get('volume_mm3'), max(.05,volume*1e-5), src)
    return r
