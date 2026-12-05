"""Check every fixed-length row against measured geometry."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug

def check(s, sc, out):
    r = s.dims
    res = run_measure(sc, [
        {'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':s.code}},
        {'command':'document.metadata','params':{}},
    ], out, slug(s.code))
    m = res[0]; b = m['bodies'][0]; bb = b['bbox']
    faces = res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    R = Rows(); src = 'S1 p.10-005'
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,src)
    left = -r['T'] if r['T'] else -r['N']
    for name,expected,actual in [
        ('left end',left,bb['min'][0]),('right end',r['L']+r['N'],bb['max'][0]),
        ('maximum diameter',r['H'],bb['max'][1]-bb['min'][1]),
    ]: R.num(name,expected,actual,.005,src)
    groups = cyl_groups(faces)
    for k in ['D','d'] + (['H'] if r['T'] else []):
        R.true('cylindrical diameter '+k,round(r[k]/2,3) in groups,src)
    # The complete turned profile volume checks groove widths, depths and both overhangs.
    volume = math.pi/4*(r['D']**2*(r['L']+r['N']-r['m'])+r['d']**2*r['m'])
    if r['T']: volume += math.pi/4*r['H']**2*r['T']
    else: volume += math.pi/4*(r['D']**2*(r['N']-r['m'])+r['d']**2*r['m'])
    R.num('turned profile volume',volume,b['volume_mm3'],max(.005,volume*.0001),src)
    R.eq('part number',s.code,find_key(res[2],'part_number'),'-')
    return R
