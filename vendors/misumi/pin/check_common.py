"""Measured checks for all table rows and the ordering inputs selected from them."""
import math
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug

def check(s,sc,out):
    r=s.dims;v=s.values;e=r|v;k=r['kind'];shaft=k.startswith('shaft')
    res=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}},{'command':'document.metadata','params':{}}],out,slug(s.code))
    R=Rows();src=f"{r['source']} p.{r['page']}";m=res[0];b=m['bodies'][0];bb=b['bbox']
    faces=res[1]['faces'] if isinstance(res[1],dict) else res[1][0]['faces']
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,src)
    left=-e['N'] if k=='ring-straight' else -e['N']-e['d']/2 if k=='cotter-straight' else -e['T'] if not shaft else 0 if 'screw' in k else -(e['N'] if 'XN' in r['type'] else e['M']*1.5)
    right=e['Y']+e['F'] if shaft else e['L']+e['N'] if k.startswith('ring') else e['L']+e['delta']-e['T'] if k=='cotter-head' else e['L']+e['d']/2+e['N'] if k=='cotter-straight' else e['L']+e['F'] if k.startswith('lock') else e['L']
    R.num('left end',left,bb['min'][0],.005,src)
    R.num('right end',right,bb['max'][0],.005,src)
    groups=cyl_groups(faces)
    R.true('main diameter D',round(e['D']/2,3) in groups,src)
    if 'ring' in k:R.true('groove diameter d',round(e['d']/2,3) in groups,src)
    if k.endswith('head') or k.startswith(('lock','tap-')) and k!='tap-both' or shaft and k!='shaft-hex-ring':
        R.true('head diameter H / A',round(e['H']/2,3) in groups,src)
    planes={i:[] for i in range(3)}
    for f in faces:
        normal=f.get('plane_normal')
        if normal:
            for i in planes:
                if abs(abs(normal[i])-1)<1e-6:planes[i].append(f['centroid'][i])
    def plane(name,axis,x):R.true(name,any(abs(y-x)<.005 for y in planes[axis]),src)
    if 'ring' in k:
        gx=e['Y']+e['F']-r['N'] if shaft else e['L']
        plane('inner groove edge',0,gx);plane('outer groove edge m',0,gx+e['m'])
        if k=='ring-straight':plane('left inner groove edge',0,0);plane('left outer groove edge',0,-e['m'])
    if k in ('lock-flat','tap-flat') or shaft and k!='shaft-hex-ring':
        width=e['W'] if shaft else e['B']
        plane('positive wrench flat',1,width/2);plane('negative wrench flat',1,-width/2)
    if shaft:plane('shoulder length Y',0,e['Y'])
    if k=='shaft-hex-ring':
        plane('hex across flats positive B',1,e['B']/2);plane('hex across flats negative B',1,-e['B']/2)
    if k.endswith('socket'):
        plane('socket depth E',0,-e['T']+e['E']);plane('socket positive B',1,e['B']/2);plane('socket negative B',1,-e['B']/2)
    if k=='set-flat':
        plane('flat depth N',2,e['D']/2-e['flat_depth']);plane('flat start F',0,e['F']);plane('flat end F+E',0,e['F']+e['E'])
    if 'cotter' in k:
        hole_groups=groups.get(round(e['d']/2,3),[])
        R.true('cotter hole diameter d',bool(hole_groups),src)
        centers=[e['L']+e['d']/2]+([-e['d']/2] if k=='cotter-straight' else [])
        for x in centers:
            R.true(f'cotter hole center x={x:g}',any(abs(o[0]-x)<.005 and abs(abs(axis[2])-1)<.005 for o,axis in hole_groups),src)
        R.true('L1 = L + printed offset',abs((right-left)-(e['L']+e['delta']))<.005,src)
    threads=res[2]['threads']
    required=[]
    if k.startswith('lock') or shaft and 'screw' not in k:required.append((e['M'],e['N'] if shaft and 'XN' in r['type'] else e['M']*1.5 if shaft else e['F']))
    if k.startswith('tap-'):required.append((e['M'],e['M']*2))
    if k=='tap-both':required.append((e['N'],e['N']*2))
    if shaft and 'screw' in k:required.append((e['M'],min(e['M']*1.5,e['Y']+e['F'])))
    if shaft and k.endswith('tap'):required.append((e['MA'],e['MA']*2))
    for size,depth in required:
        R.true(f'M{size:g} thread, depth {depth:g}',any(t.get('designation')==f'M{size:g}' and abs(abs(t['end']-t['start'])-depth)<.02 for t in threads),src)
    R.eq('part number',s.code,find_key(res[3],'part_number'),'-')
    R.true('nominal D tolerance recorded',f"{r['upper']:.3f}/{r['lower']:.3f}" in s.description,src)
    return R
