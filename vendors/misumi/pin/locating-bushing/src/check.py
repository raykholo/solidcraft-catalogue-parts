"""Geometric checks against the selected catalogue row, including mounting details."""
import math
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
from .part import CFG


def check(b,sc,out):
    result=run_measure(sc,[{'command':'inspect.measure','params':{}},
                           {'command':'model.faces','params':{'body':b.code}},
                           {'command':'document.metadata','params':{}}],out,slug(b.code))
    m=result[0];body=m['bodies'][0];bb=body['bbox']
    response=result[1]
    faces=response['faces'] if isinstance(response,dict) else response[0]['faces']
    g=cyl_groups(faces);R=Rows();cite=f'{b.r["source"]} {b.r["page"]}'
    R.eq('one closed body',1,m['body_count'] if body['closed'] else 0,cite)
    R.num('overall length L+T',b.L+b.r['T'],bb['max'][0]-bb['min'][0],.005,cite)
    R.num('origin at outer flange face',0,bb['min'][0],.005,cite)
    H=b.r['H'] or b.r['D']
    width=b.r['B'] if CFG['shape']=='compact' else H
    if CFG['slot'] and not b.r['n']:
        width=H-b.r['notch_diameter']**2/(4*H)
    R.num('outer width along Y',width,bb['max'][1]-bb['min'][1],.005,cite)
    R.num('outer height along Z',H,bb['max'][2]-bb['min'][2],.005,cite)
    def planes(axis):
        return [f['centroid'] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6]
    def atx(x):return any(abs(c[0]-x)<.005 for c in planes(0))
    def cylinders(d):
        return [(o,a) for o,a in g.get(round(d/2,3),[]) if abs(abs(a[0])-1)<1e-6]
    R.true('barrel nominal D',bool(cylinders(b.r['D'])),cite+' D')
    if b.r['T']:
        R.true('flange thickness T',atx(b.r['T']),cite+' T')
        R.true('flange outer circle H',bool(cylinders(H)),cite+' H')
    if CFG['shape']=='compact':
        flats=planes(1)
        R.true('flange flats B',all(any(abs(c[1]-side*b.r['B']/2)<.005 for c in flats) for side in (-1,1)),cite+' B')
    if CFG['slot']:
        arc=cylinders(b.W);offset=(b.P-b.W)/2
        R.true('slot arc diameter W',bool(arc),cite+' W')
        for sign in (-1,1):
            R.true(f'slot arc centre {sign}',any(abs(o[1])<.005 and abs(o[2]-sign*offset)<.005 for o,a in arc),cite+' P/W')
        R.true('slot width W between flats',all(any(abs(c[1]-sign*b.W/2)<.005 for c in planes(1)) for sign in (-1,1)),cite+' W')
    else:
        R.true('bore P on the axis',any(math.hypot(o[1],o[2])<.005 for o,a in cylinders(b.P)),cite+' P')
    if CFG['groove']:
        mid=b.r['T']+b.L/2;half=b.r['groove_width']/2
        R.true('fixing groove width and midpoint',atx(mid-half) and atx(mid+half),cite+' groove width/L/2')
        R.true('fixing groove depth',bool(cylinders(b.r['D']-2*b.r['groove_depth'])),cite+' groove depth')
    if b.r['n']:
        def mounting(d):
            return [(o,a) for o,a in cylinders(d) if abs(math.hypot(o[1],o[2])-b.r['A']/2)<.005]
        holes=mounting(b.r['hd'])
        R.eq('mounting hole count and pitch A',int(b.r['n']),len(holes),cite+' A/d')
        for i in range(int(b.r['n'])):
            angle=math.pi/2+i*(math.pi if CFG['shape']=='compact' else 2*math.pi/b.r['n'])
            y,z=b.r['A']/2*math.cos(angle),b.r['A']/2*math.sin(angle)
            R.true(f'mounting centre {i+1}',any(abs(o[1]-y)<.005 and abs(o[2]-z)<.005 for o,a in holes),cite+' A')
        if b.r['cb']:
            R.eq('counterbore diameter/count',int(b.r['n']),len(mounting(b.r['cb'])),cite+' d1')
            floors=[c for c in planes(0) if abs(c[0]-(b.r['T']-b.r['dep']))<.005 and abs(math.hypot(c[1],c[2])-b.r['A']/2)<.005]
            R.eq('counterbore depth from barrel face',int(b.r['n']),len(floors),cite+' h')
    if CFG['slot'] and not b.r['n']:
        R.true('flange fixing notch diameter and centre',any(abs(o[1]-H/2)<.005 and abs(o[2])<.005 for o,a in cylinders(b.r['notch_diameter'])),cite+' notch')
    if CFG['fixed']:
        er=b.r['entry_radius'];p=b.P/2
        removed=math.pi*(2*p*er*er+5*er**3/3-math.pi*(p+er)*er*er/2)
        chamfer=b.r['outer_chamfer'];rh=b.r['H']/2
        removed+=math.pi*(rh*chamfer*chamfer-chamfer**3/3)
        volume=math.pi/4*((b.r['D']**2-b.P**2)*b.L+(b.r['H']**2-b.P**2)*b.r['T'])-removed
        R.num('printed entry R and outer chamfer / independent volume',volume,body['volume_mm3'],max(1e-4,volume*1e-5),cite+' R/C')
    R.eq('part number',b.code,find_key(result[2],'part_number'),'-')
    return R
