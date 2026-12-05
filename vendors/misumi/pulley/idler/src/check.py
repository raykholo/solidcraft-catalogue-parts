"""Check every selected catalogue row, keeping approximate geometry out of assertions."""
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from .idler import bearing_count

def check(s, sc, out):
    pre=run_measure(sc,[dict(command='inspect.measure',params={})],out,slug(s.code)+'.bodies')[0]
    bodies=pre['bodies']
    cmds=[dict(command='model.faces',params=dict(body=b['name'])) for b in bodies]
    cmds += [dict(command='document.metadata',params={})]
    r=run_measure(sc,cmds,out,slug(s.code))
    R=Rows();src=f'{s.source} {s.page}';count=bearing_count(s)
    R.eq('Closed pulley and bearing bodies',1+count,sum(bool(b['closed']) for b in bodies),src)
    if not bodies: return R
    lo=[min(b['bbox']['min'][i] for b in bodies) for i in range(3)]
    hi=[max(b['bbox']['max'][i] for b in bodies) for i in range(3)]
    for axis in (0,1):R.num(f'Flange diameter F axis {axis}',s.F,hi[axis]-lo[axis],.01,src)
    R.num('Overall width W',s.W,hi[2]-lo[2],.005,src)
    faces=[]
    for reply in r[:-1]: faces += reply['faces'] if isinstance(reply,dict) else reply[0]['faces']
    g=cyl_groups(faces)
    R.true('Shaft bore d',round(s.d/2,3) in g,src)
    R.true('Tooth-top or flat diameter OD',round(s.OD/2,3) in g,src)
    if s.E:R.true('Exposed flange-root diameter E',round(s.E/2,3) in g,src)
    if s.Dh:R.true('Internal relief Dh',round(s.Dh/2,3) in g,src)
    if s.F>s.OD:
        z=[f['centroid'][2] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6]
        R.true('Clear width A between flanges',any(abs(a-b-s.A)<.005 for a in z for b in z),src)
    bearings=[b for b in bodies if 'Bearing ' in b['name']]
    R.eq('Catalogue bearing quantity',count,len(bearings),src)
    for i,b in enumerate(sorted(bearings,key=lambda b:b['bbox']['min'][2])):
        bb=b['bbox'];z=0 if s.layout=='sides' and i==0 else s.W-s.B if s.layout=='sides' else s.S+i*s.B
        R.num(f'Bearing {i+1} width B',s.B,bb['max'][2]-bb['min'][2],.005,src)
        R.num(f'Bearing {i+1} axial location',z,bb['min'][2],.005,src)
        if s.D:
            R.num(f'Bearing {i+1} diameter D',s.D,bb['max'][0]-bb['min'][0],.01,src)
    # PD is a mathematical reference circle, not a physical face.
    # Tooth count is retained as a configuration parameter; the flank profile is approximate.
    R.eq('Part number',s.code,find_key(r[-1],'part_number'),'-')
    return R
