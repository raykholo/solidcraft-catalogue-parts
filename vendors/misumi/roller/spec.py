"""Measure catalogue profile transitions, bores, widths and threaded features."""
import json,math
from runtime.check import Rows, cyl_groups, find_key

def check(part,path,out,run_measure):
    row=part.row; src=row['source']+' '+row['page']; result=Rows()
    profiles=json.loads(row['profiles']); names=[p['name'] for p in profiles]
    reports=run_measure(path,[{'command':'inspect.measure','params':{}},
        {'command':'model.threads','params':{}},
        {'command':'document.metadata','params':{}}]+
        [{'command':'model.faces','params':{'body':n}} for n in names],out,'roller')
    bodies={b['name']:b for b in reports[0]['bodies']}
    result.eq('Closed catalogue bodies',len(profiles),sum(bool(b['closed']) for b in bodies.values()),src)
    for p,rep in zip(profiles,reports[3:]):
        n=p['name']; b=bodies.get(n); result.true(n+' exists',b is not None,src)
        if b is None: continue
        points=p['points']; lo=min(x for x,r in points); hi=max(x for x,r in points); radius=max(r for x,r in points)
        for axis,want in [(0,hi-lo),(1,2*radius),(2,2*radius)]:
            # Spanner flats remove the maximum circular extent along Y only.
            if n.endswith('Shaft') and row.get('W') and axis in [1,2]: continue
            result.num(n+f' extent {axis}',want,b['bbox']['max'][axis]-b['bbox']['min'][axis],.02,src)
        faces=rep['faces']; groups=cyl_groups(faces)
        for a,z in zip(points,points[1:]+points[:1]):
            if a[1]==z[1] and a[1]>0 and a[0]!=z[0] and not (part.code.startswith('C-ROR') and row.get('dh') and abs(a[1]-float(row['dh'])/2)<1e-9):
                result.true(n+f' cylinder radius {a[1]:g}',round(a[1],3) in groups,src)
            if a[0]==z[0] and a[1]!=z[1] and not (n.endswith('Lining') and row.get('R2') and abs(max(r for x,r in points)-min(r for x,r in points)-float(row['R2']))<1e-9):
                planes=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
                result.true(n+f' shoulder x={a[0]:g}',any(abs(v-a[0])<.02 for v in planes),src)
    if row.get('R2'):
        q=float(row['R2']); R=float(row['D'])/2; inner=float(row['D1'])/2; length=float(row['L'])
        removed=2*math.pi*((2-math.pi/2)*R*q*q+(math.pi/2-5/3)*q*q*q)
        nominal=math.pi*(R*R-inner*inner)*length-removed
        lining=next((b for name,b in bodies.items() if name.endswith('Lining')),None)
        result.num('Two printed R2 edge rounds, lining volume',nominal,lining['volume_mm3'] if lining else None,max(.01,nominal*1e-5),src)
    face_map={p['name']:rep['faces'] for p,rep in zip(profiles,reports[3:])}
    core=next((fs for name,fs in face_map.items() if name.endswith('Core')),[])
    shaft=next((fs for name,fs in face_map.items() if name.endswith('Shaft')),[])
    for hole in json.loads(row['holes']):
        want=hole['direction']; x=hole['position'][0]
        axes=[(f['cylinder']['origin'],f['cylinder']['axis']) for f in core if f.get('cylinder')]
        result.true(hole['name']+' axis at catalogue axial position',any(
            abs(origin[0]-x)<.02 and abs(abs(sum(a*b for a,b in zip(axis,want)))-1)<1e-5
            for origin,axis in axes),src)
    def plane_at(faces,axis,value):
        return any(f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6 and abs(f['centroid'][axis]-value)<.02 for f in faces)
    if row.get('key_b') and float(row['key_b']):
        width=float(row['key_b']); top=float(row['d'])/2+float(row['key_t'])
        result.true('Keyway width b',plane_at(core,1,-width/2) and plane_at(core,1,width/2),src)
        result.true('Keyway radial height t',plane_at(core,2,top),src)
    if row.get('W'):
        for axis,key in [(1,'W'),(2,'shaft_B')]:
            value=float(row[key])/2
            result.true('Shaft flats '+key,plane_at(shaft,axis,-value) and plane_at(shaft,axis,value),src)
        result.true('Retaining groove diameter r',round(float(row['r'])/2,3) in cyl_groups(shaft),src)
        result.true('Retaining groove width m',plane_at(shaft,0,-float(row['m'])) and plane_at(shaft,0,0),src)
    if row.get('G') and shaft:
        g=float(row['G'])/2
        socket=[]
        for f in shaft:
            normal=f.get('plane_normal')
            if normal and abs(normal[0])<1e-6:
                offset=abs(sum(a*b for a,b in zip(normal,f['centroid'])))
                if abs(offset-g)<.02: socket.append(f)
        result.at_least('Hex socket across flats G',6,len(socket),src,'Depth is appearance only')
    threads=reports[1]['threads']
    wanted=[c['params'].get('thread',c['params'].get('designation')) for c in json.loads(row['recipe']) if c['command'] in ['solid.hole','solid.thread']]
    for designation in set(wanted):
        result.eq(designation+' thread count',wanted.count(designation),sum(t['designation']==designation for t in threads),src)
    result.eq('No additional threads',len(wanted),len(threads),src)
    result.eq('Part number metadata',part.code,find_key(reports[2],'part_number'),src)
    return result
