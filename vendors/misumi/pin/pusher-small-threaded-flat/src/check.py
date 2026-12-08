"""Published pusher envelope, wrench flats, nose and nominal thread geometry."""
import math
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug
from .part import CFG,TYPES


def check(b,sc,out):
    result=run_measure(sc,[{'command':'inspect.measure','params':{}},
                           {'command':'model.faces','params':{'body':b.code}},
                           {'command':'document.metadata','params':{}}],out,slug(b.code))
    m=result[0];body=m['bodies'][0];bb=body['bbox'];R=Rows();cite=f'S1 {b.r["page"]}'
    response=result[1];faces=response['faces'] if isinstance(response,dict) else response[0]['faces']
    R.eq('one closed body',1,m['body_count'] if body['closed'] else 0,cite)
    for axis,value in enumerate([b.r['L']+b.r['stud_length'],b.r['D'],b.r['D']]):
        R.num('nominal envelope '+str(axis),value,bb['max'][axis]-bb['min'][axis],.005,cite)
    R.num('nose datum',0,bb['min'][0],.005,cite)
    def planes(axis):
        return [f['centroid'] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6]
    def atx(value):return any(abs(c[0]-value)<.005 for c in planes(0))
    R.true('body length L / mounting face',atx(b.r['L']),cite+' L')
    R.true('flat axial start L-l2',atx(b.r['L']-b.r['l2']),cite+' l2')
    for sign in (-1,1):
        R.true(f'wrench flat {sign} at W/2',any(abs(c[1]-sign*b.r['W']/2)<.005 and abs(c[0]-(b.r['L']-b.r['l2']/2))<.005 for c in planes(1)),cite+' W/l2')
    g=cyl_groups(faces)
    thread=[(o,a) for o,a in g.get(round(b.r['M']/2,3),[]) if abs(abs(a[0])-1)<1e-6 and math.hypot(o[1],o[2])<.005]
    R.true('nominal thread diameter M',bool(thread),cite+' M')
    if CFG['threaded']:
        R.true('stud end L+m',atx(b.r['L']+b.r['stud_length']),cite+' m')
    else:
        R.true('tapped bore depth',atx(b.r['L']-b.r['depth']),cite+' depth')
    # Volume independently integrates the printed axial outline. Cutting two flat
    # caps removes l2 times the circular-segment areas; the nose is untouched.
    radius=b.r['D']/2
    if int(TYPES[b.type]['round']):
        sphere=b.r['SR'];sag=sphere-math.sqrt(sphere*sphere-radius*radius)
        volume=math.pi*sag*sag*(sphere-sag/3)+math.pi*radius*radius*(b.r['L']-sag)
        label='spherical nose SR'
    else:
        edge=b.r['R'];a=radius-edge
        nose=math.pi*(a*a*edge+math.pi*a*edge*edge/2+2*edge**3/3)
        volume=nose+math.pi*radius*radius*(b.r['L']-edge)
        label='flat nose edge radius R'
    half=b.r['W']/2
    segment=radius*radius*math.acos(half/radius)-half*math.sqrt(radius*radius-half*half)
    volume-=2*segment*b.r['l2']
    volume+=math.pi*b.r['M']**2/4*(b.r['stud_length'] if CFG['threaded'] else -b.r['depth'])
    R.num(label+' and independent nominal volume',volume,body['volume_mm3'],max(1e-4,volume*1e-5),cite+' D/L/R/SR/W/l2/M/depth/m')
    R.eq('part number',b.code,find_key(result[2],'part_number'),'-')
    return R
