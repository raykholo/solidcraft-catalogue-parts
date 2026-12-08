"""Measure the nominal interface independently of construction commands."""
from runtime.check import Rows, run_measure, hole_cylinders
from runtime.sc import slug

def check(s, sc, out):
    R=Rows(); d=s.dims; cite=f'{d["source"]} printed {d["page"]}'
    bodies=run_measure(sc,[dict(command='inspect.measure',params={})],out,slug(s.code))[0]['bodies']
    R.eq('body count',1,len(bodies),cite)
    R.eq('closed solid count',1,sum(b['closed'] for b in bodies),cite)
    if not bodies: return R
    reply=run_measure(sc,[dict(command='model.faces',params=dict(body=bodies[0]['name']))],out,slug(s.code)+'.faces')[0]
    faces=reply['faces']; cyl=hole_cylinders(faces)
    holes=[c for c in cyl if abs(c['radius']-d['hole']/2)<.005]
    R.eq('mounting hole count',4,len(holes),cite)
    for x in (-1,1):
        for y in (-1,1):
            R.true(f'hole centre {x},{y}',any(abs(c['origin'][0]-x*d['spacing']/2)<.005 and abs(c['origin'][1]-y*d['spacing']/2)<.005 for c in holes),cite)
    for k in ('pilot','shaft'):
        R.true(k+' diameter',any(abs(c['radius']-d[k]/2)<.005 for c in cyl),cite)
    planes=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(f['plane_normal'][2])>.999]
    for name,z in [('front face',0),('pilot height',d['pilot_h']),('shaft length',d['shaft_l']),('body length',-s.length),('hole depth',-d['hole_depth'])]+([('rear shaft',-s.length-d['rear_l'])] if s.option=='DS' else []):
        R.true(name,any(abs(v-z)<.005 for v in planes),cite)
    R.num('frame square X',d['square'],bodies[0]['bbox']['max'][0]-bodies[0]['bbox']['min'][0],.005,cite)
    # Lead exit projects beyond the Y envelope; measure the body's side planes.
    for axis in (0,1):
        for sign in (-1,1):
            R.true(f'frame side {axis} {sign}',any(f.get('plane_normal') and abs(f['plane_normal'][axis])>.999 and abs(f['centroid'][axis]-sign*d['square']/2)<.005 for f in faces),cite)
    return R
