"""Inspect catalogue envelopes, cylindrical interfaces, flats/keyways and mounting centres."""
from runtime.check import Rows, run_measure
from runtime.sc import slug
import math
def check(s,sc,out):
    d=s.d; source=d['source']+' '+d['page']; R=Rows()
    res=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}}],out,slug(s.code))
    m=res[0]; b=m['bodies'][0];bb=b['bbox']; faces=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,source)
    for axis in [0,1]:R.num('body envelope '+str(axis),max(d['width'],d['gear_width']),bb['max'][axis]-bb['min'][axis],0.005,source)
    R.num('rear body datum',-d['length'],bb['min'][2],0.005,source)
    R.num('shaft end',d['gear_length']+d['extension'],bb['max'][2],0.005,source)
    cyl=[f['cylinder'] for f in faces if f.get('cylinder') and abs(abs(f['cylinder']['axis'][2])-1)<1e-6]
    for label in ['pilot','shaft']:
        R.true(label+' diameter',any(abs(c['radius']-d[label]/2)<0.005 and abs(c['origin'][0])+abs(c['origin'][1])<0.005 for c in cyl),source)
    zplanes=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
    R.true('pilot projection',any(abs(z-d['gear_length']-d['pilot_length'])<0.005 for z in zplanes),source)
    spacing=d['pcd']/math.sqrt(2) if d['pcd'] else d['spacing']
    if not d['thread']:
        centres={(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cyl if abs(c['radius']-d['hole']/2)<0.005}
        R.true('four mounting holes and pitch',all((round(x*spacing/2,3),round(y*spacing/2,3)) in centres for x in [-1,1] for y in [-1,1]),source)
    else:
        R.true('mounting thread designation',d['thread'] in str(res[2]),source)
        # Hole side surfaces locate tapped holes independently of their minor diameter.
        centres={(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cyl}
        R.true('four tapped mounting centres',all((round(x*spacing/2,3),round(y*spacing/2,3)) in centres for x in [-1,1] for y in [-1,1]),source)
    for label,k in [('flat','flat'),('keyway','key_height')]:
        if d[k]:
            planes=[f['centroid'][1] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][1])-1)<1e-6]
            R.true(label+' floor',any(abs(y-(d[k]-d['shaft']/2))<0.005 for y in planes),source)
    if d['flat_length'] and not d['gear_length']:
        start=d['gear_length']+d['extension']-d['flat_length']
        R.true('shaft flat axial start',any(abs(z-start)<0.005 for z in zplanes),source)
    if d['key_width']:
        xs=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
        R.true('keyway width',all(any(abs(x-sign*d['key_width']/2)<0.005 for x in xs) for sign in [-1,1]),source)
        R.true('keyway axial ends',all(any(abs(z-end)<0.005 for z in zplanes) for end in [d['key_offset'],d['key_offset']+d['key_length']]),source)
    if d['gear_length']:
        R.true('gear housing length',any(abs(z-d['gear_length'])<0.005 for z in zplanes),source)
    if d['flange']:
        R.true('flange thickness LG',any(abs(z+d['flange'])<0.005 for z in zplanes),source)
        R.true('shaft end thread',d['tip_thread'] in str(res[2]),source)
        R.true('shaft end tap depth',any(abs(z-(d['extension']-d['tip_depth']))<0.005 for z in zplanes),source)
    if d['thread'] and not d['gear_length']:
        R.true('mount thread depth',any(abs(z+d['depth'])<0.005 for z in zplanes),source)
    return R
