"""Measured checks for every ball spline envelope row and configured end field."""
import math
from runtime.check import Rows, cyl_groups
from runtime.sc import slug


def check(b, sc, out, run_measure):
    r=b.row; p=b.values(); src=f"{r['source']} {r['page']}"
    shape='Round' if r['D2'] else 'Straight'
    names=['Shaft']+[f'Nut{i}{shape}' for i in range(1,b.nuts+1)]
    measured=run_measure(sc,[{'command':'inspect.measure','params':{}}, {'command':'model.threads','params':{}}],out,slug(b.code))
    R=Rows(); bodies=measured[0]['bodies']
    R.eq('body count',len(names),len(bodies),src)
    def body_named(name):
        exact=next((x for x in bodies if x['name']==name),None)
        return exact or next((x for x in bodies if x['name'].endswith(name)),None)
    for i,name in enumerate(names):
        body=body_named(name)
        R.true(name+' exists',body is not None,src)
        if body is None: continue
        R.true(name+' is closed',body['closed'],src)
        bb=body['bbox']
        for axis,expected in [(0,b.L if i==0 else r['L1']),(1,r['D'] if i==0 else r['D2'] or r['D1']),(2,r['D'] if i==0 else r['D2'] or r['D1'])]:
            R.num(f'{name} extent {axis}',expected,bb['max'][axis]-bb['min'][axis],.005,src)
        res=run_measure(sc,[{'command':'model.faces','params':{'body':body['name']}}],out,slug(b.code)+name)
        faces=res[0]['faces'] if isinstance(res[0],dict) else res[0][0]['faces']
        g=cyl_groups(faces)
        xs=[f['centroid'][0] for f in faces if f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<1e-6]
        def plane(label,x): R.true(name+' '+label,any(abs(v-x)<.005 for v in xs),src)
        dims=['D'] if i==0 else ['D','D1']+(['D2','X','Y'] if r['D2'] else [])
        if i==0 and r['d']: dims.append('d')
        for dim in dims: R.true(name+' cylinder '+dim,round(r[dim]/2,3) in g,src)
        if i==0:
            plane('left end',0);plane('right end',b.L)
            if b.F:
                plane('left shoulder F',b.F)
                R.true('P cylinder',round(b.P/2,3) in g,src)
            if b.E:
                plane('right shoulder L-E',b.L-b.E)
                R.true('Q cylinder',round(b.Q/2,3) in g,src)
            if b.B:
                R.true('external M major cylinder',round(b.M/2,3) in g,src)
                if b.M != b.P: plane('external thread shoulder B',b.B)
            if b.row['kind'] in ('plain','one-stepped','both-stepped','threaded'):
                volume=math.pi/4*(r['D']**2*(b.L-b.F-b.E)+b.P**2*(b.F-b.B)
                                  +b.Q**2*b.E+b.M**2*b.B-r['d']**2*b.L)
                R.num('shaft analytic envelope volume',volume,body['volume_mm3'],max(.01,volume*1e-5),src)
        else:
            x=bb['min'][0]  # Measure relative thicknesses; axial placement is appearance.
            # Absolute nut location is appearance; only the relative faces are certified.
            if r['D2']:
                plane('flange thickness H',x+r['H'])
                plane('counterbore depth Z',x+r['Z'])
                for radius in ('X','Y'):
                    axes=g.get(round(r[radius]/2,3),[])
                    R.eq(name+' '+radius+' mounting hole count',b.rules['hole_count'],len(axes),src)
                    for j in range(int(b.rules['hole_count'])):
                        angle=math.radians(b.rules['hole_angle']+j*360/b.rules['hole_count'])
                        y,z=r['pcd']/2*math.cos(angle),r['pcd']/2*math.sin(angle)
                        R.true(f'{name} {radius} axis at {j} PCD',any(abs(o[1]-y)<.005 and abs(o[2]-z)<.005 for o,a in axes),src)
            volume=math.pi/4*(r['D1']**2-r['D']**2)*r['L1']
            if r['D2']:
                volume+=math.pi/4*(r['D2']**2-r['D1']**2)*r['H']
                volume-=b.rules['hole_count']*math.pi/4*(r['X']**2*r['H']+(r['Y']**2-r['X']**2)*r['Z'])
            R.num(name+' analytic envelope volume',volume,body['volume_mm3'],max(.01,volume*1e-5),src)
    threads=measured[1]['threads']
    def thread(label,m,a,z):
        ranges=[]
        for t in threads:
            if t['designation']!=f'M{m}': continue
            start=t['axis_point'][0]+t['axis'][0]*t['start']
            end=t['axis_point'][0]+t['axis'][0]*t['end']
            ranges.append(tuple(sorted((start,end))))
        R.true(label+f' M{m} axial extent',any(abs(x-a)<.02 and abs(y-z)<.02 for x,y in ranges),src)
    if b.row['kind'] in ('one-tapped','both-tapped'): thread('left tap',b.M,0,b.rules['tap_depth_factor']*b.M)
    if b.N: thread('right tap',b.N,b.L-b.rules['tap_depth_factor']*b.N,b.L)
    if b.B: thread('external thread',b.M,0,b.B)
    return R
