"""Measure each active catalogue row; unmodelled appearance never supplies a pass."""
from runtime.check import Rows, run_measure, find_key
from runtime.sc import slug
from . import screw as sh

def check(s, sc, out):
    r=run_measure(sc,[{'command':'inspect.measure','params':{}}, {'command':'model.faces','params':{'body':s.code}}, {'command':'model.threads','params':{}}, {'command':'component.metadata','params':{'component':s.code}}, {'command':'document.metadata','params':{}}],out,slug(s.code))
    m=r[0]; b=m['bodies'][0]; bb=b['bbox']; h=s.head; v=s.dims
    f=r[1]; faces=f['faces'] if isinstance(f,dict) else f[0]['faces']
    R=Rows(); src='S1 p.'+h['page']; tol=.006
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,src)
    R.num('head diameter A1 across X',v['hd'],bb['max'][0]-bb['min'][0],tol,src)
    R.num('head diameter A1 across Y',v['hd'],bb['max'][1]-bb['min'][1],tol,src)
    total=v['length']+v['e']+v['hh']
    R.num('overall length L + H (+ E for shoulder)',total,bb['max'][2]-bb['min'][2],tol,src)
    cylinders=[f['cylinder'] for f in faces if f.get('cylinder')]
    def cylinder(label,d,source):
        R.true(label,any(abs(c['radius']*2-d)<tol for c in cylinders),source)
    cylinder('head cylinder A1',v['hd'],src)
    if sh.SHOULDER:
        cylinder('shoulder D',v['d'],src)
        cylinder('thread neck G',v['nd'],'S1 p.21 Table I-13 continued')
        cylinder('thread blank DT',v['td'],'S1 p.21 Table I-13 continued')
    else: cylinder('shank D',v['d'],src)
    planes=[]
    for f in faces:
        n=f.get('plane_normal')
        if n and abs(abs(n[2])-1)<1e-6: planes.append(f['centroid'][2])
    bearing=v['e']+v['length']
    bearing_planes=[z for z in planes if abs(z-bearing)<tol]
    R.true('head bearing plane at L (+ E)',bool(bearing_planes),src)
    if bearing_planes:
        R.num('head height H',v['hh'],bb['max'][2]-bearing_planes[0],tol,src)
    actual_head=bb['max'][0]-bb['min'][0]
    R.true('head diameter within published limits',float(h['head_min'])*25.4-tol<=actual_head<=float(h['head_max'])*25.4+tol,src)
    dk='shoulder' if sh.SHOULDER else 'body'
    measured_d=[c['radius']*2 for c in cylinders if abs(c['radius']*2-v['d'])<tol]
    R.true('body or shoulder diameter within published limits',any(float(h[dk+'_min'])*25.4-tol<=d<=float(h[dk+'_max'])*25.4+tol for d in measured_d),src)
    R.true('socket floor at H minus engagement',any(abs(z-(total-v['depth']))<tol for z in planes),src)
    if sh.SHOULDER:
        R.true('shoulder end plane at E',any(abs(z-v['e'])<tol for z in planes),'S1 p.21 Table I-13 E')
        R.true('neck begins at E minus W',any(abs(z-(v['e']-v['w']))<tol for z in planes),'S1 p.21 Table I-13 W')
    if s.drive=='HEX':
        # Three pairs of parallel axial walls. Their distance from the axis is J/2.
        walls=[]
        for f in faces:
            n=f.get('plane_normal'); c=f.get('centroid')
            if n and c and abs(n[2])<1e-6 and abs(abs(n[0]*c[0]+n[1]*c[1])-v['socket']/2)<tol:
                walls.append(f)
        R.eq('six hex walls at J/2',6,len(walls),src+' J')
    threads=r[2]['threads']
    match=[t for t in threads if t['designation']==sh.solid_thread_designation(s.thread['designation'])]
    R.eq('one catalogue thread designation',1,len(match),'S1 p.'+s.thread['page'])
    if match:
        t=match[0]; axis=t['axis'][2]; p=t['axis_point'][2]
        ends=sorted([p+axis*t['start'],p+axis*t['end']])
        R.num('thread starts at tip',0,ends[0],.02,'S1 p.'+s.grip[2])
        R.num('full-form thread length',v['lt'],ends[1]-ends[0],.02,'S1 p.'+s.grip[2])
    if not sh.SHOULDER:
        g,lb,page=s.grip
        R.num('full-form thread begins at catalogue grip LG',g*25.4,v['length']-(abs(match[0]['end']-match[0]['start']) if match else -1),.02,'S1 p.'+page)
        if lb is not None:
            R.true('measured full-form boundary covers published body minimum LB',bool(match) and v['length']-abs(match[0]['end']-match[0]['start'])>=lb*25.4-.02,'S1 p.'+page,'Runout transition is appearance; its shape is not inspected')
    R.true('length is a catalogue standard length',sh.length_ok(s.size,s.length),'S1 p.22 note 10' if sh.SHOULDER else 'S1 p.14 Standard Lengths')
    material=sh.MATERIALS[(s.size,s.mat)]
    R.eq('catalogue material',s.material,find_key(r[3],'material').split(';')[0] if find_key(r[3],'material') else None,'S1 p.'+material['page'])
    R.eq('part number',s.code,find_key(r[3],'part_number'),'-')
    R.eq('description',s.description,find_key(r[3],'description'),'-')
    R.eq('document part number',s.code,find_key(r[4],'part_number'),'-')
    return R
