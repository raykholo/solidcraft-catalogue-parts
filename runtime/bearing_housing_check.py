"""Catalogue measurements for each bearing-housing data row, shared by families."""
from runtime.check import Rows

def cylinders(faces, diameter, axis=2):
    return [f['cylinder'] for f in faces if f.get('cylinder') and abs(2*f['cylinder']['radius']-diameter)<0.005 and abs(abs(f['cylinder']['axis'][axis])-1)<1e-6]

def check(part, sc, out, run_measure):
    from runtime.sc import slug
    r=part.d;names=['Housing']+[f'Bearing {i}' for i in range(1,int(r['count'])+1)]
    if r['cfront']:names.append('Cover front')
    if r['cback']:names.append('Cover back')
    data=run_measure(sc,[{'command':'inspect.measure','params':{}}]+[{'command':'model.faces','params':{'body':n}} for n in names],out,slug(part.code))
    R=Rows();cite=f"{r['source']} {r['page']}";bodies=data[0]['bodies']
    R.eq('Closed body count',len(names),sum(b['closed'] for b in bodies),cite)
    fs={n:(x['faces'] if isinstance(x,dict) else x[0]['faces']) for n,x in zip(names,data[1:])}
    # Face extents establish each named body; neither body reply order nor volume
    # heuristics can confuse identical bearing envelopes.
    def extent(faces,axis):
        points=[]
        for f in faces:
            bb=f.get('bbox')
            if bb:points.extend([bb['min'][axis],bb['max'][axis]])
        return max(points)-min(points) if points else None
    # inspect.measure provides names on current hosts. Fall back to the stable
    # creation order only for hosts that omit names entirely.
    byname={b.get('name',b.get('body','')):b for b in bodies}
    def body(n):
        if n in byname:return byname[n]
        return bodies[names.index(n)]
    def span(n,axis):
        bb=body(n)['bbox'];return bb['max'][axis]-bb['min'][axis]
    R.true('Shoulder bore dh',bool(cylinders(fs['Housing'],r['dh'])),cite)
    R.true('Bearing seat D',bool(cylinders(fs['Housing'],r['D'])),cite)
    tee=r['shape']=='tee'
    if tee:
        for label,axis,want in [('Base width',0,r['fw']),('Height',1,r['H']),('Depth',2,r['L'])]:R.num(label,want,span('Housing',axis),0.005,cite)
        for axis,coordinate,label in [(1,r['fs'],'Base S'),(0,r['bw']/2,'Upright L2/2')]:
            R.true(label,any(f.get('plane_normal') and abs(abs(f['plane_normal'][axis])-1)<1e-6 and abs(abs(f['centroid'][axis])-coordinate)<0.005 for f in fs['Housing']),cite)
        positions={(round(c['origin'][0],3),round(c['origin'][2],3)) for c in cylinders(fs['Housing'],r['hd'],1)}
        want={(round(sx*r['px']/2,3),round(r['L']/2+sz*r['pz']/2,3)) for sx in (-1,1) for sz in (-1,1)}
        R.true('Mounting L1, G, count',positions==want,cite)
        if r['gw']:
            R.true('Key groove width and depth',all(any(f.get('plane_normal') and abs(abs(f['plane_normal'][ax])-1)<1e-6 and abs(f['centroid'][ax]-val)<0.005 for f in fs['Housing']) for ax,val in [(0,r['gw']/2),(0,-r['gw']/2),(1,r['gh'])]),cite)
    else:
        R.num('Housing overall L',r['L'],span('Housing',2),0.005,cite)
        R.num('Flange extent H',r['H'],span('Housing',1),0.005,cite)
        if r['shape']=='compact':R.num('Compact width W',r['W'],span('Housing',0),0.005,cite)
        R.true('Flange thickness and location',all(any(f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6 and abs(f['centroid'][2]-z)<0.005 for f in fs['Housing']) for z in [r['fz'],r['fz']+r['T']]),cite)
        if r['D1']:R.true('Pilot diameter D1',bool(cylinders(fs['Housing'],r['D1'])),cite)
        if r['shape']=='square':
            from math import sqrt
            R.true('Square K flats',any(f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1/sqrt(2))<1e-5 and abs(abs(f['centroid'][0])+abs(f['centroid'][1])-r['K']/sqrt(2))<0.005 for f in fs['Housing']),cite)
        positions={(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cylinders(fs['Housing'],r['hd'])}
        if r['shape']=='compact':want={(round(sx*r['F']/2,3),round(sy*r['A']/2,3)) for sx in (-1,1) for sy in (-1,1)}
        elif r['shape']=='round45':
            from math import sqrt
            want={(round(sx*r['P']/(2*sqrt(2)),3),round(sy*r['P']/(2*sqrt(2)),3)) for sx in (-1,1) for sy in (-1,1)}
        else:want={(r['P']/2,0),(-r['P']/2,0),(0,r['P']/2),(0,-r['P']/2)}
        R.true('Mounting diameter and centres',positions==want,cite)
        if r['cb']:
            cb=cylinders(fs['Housing'],r['cb']);R.true('Counterbore diameter and centres',{(round(c['origin'][0],3),round(c['origin'][1],3)) for c in cb}==want,cite)
            R.true('Counterbore depth H1',any(f.get('plane_normal') and abs(abs(f['plane_normal'][2])-1)<1e-6 and abs(f['centroid'][2]-(r['fz']+r['T']-r['ch']))<0.005 for f in fs['Housing']),cite)
    for i in range(1,int(r['count'])+1):
        n=f'Bearing {i}';w=r['B3'] if i==3 else r['B']
        R.num(n+' width B',w,span(n,2),0.005,cite)
        R.true(n+' OD and bore',bool(cylinders(fs[n],r['D'])) and bool(cylinders(fs[n],r['d'])),cite)
        if r['combined']:
            R.true('Thrust envelope diameter D2',bool(cylinders(fs[n],r['cd'])),cite)
        R.num(n+' axial position',r[f'z{i}'],body(n)['bbox']['min'][2],0.005,cite)
        if tee:R.true(n+' centre height h',all(abs(c['origin'][1]-r['hc'])<0.005 for c in cylinders(fs[n],r['d'])),cite)
    for n in names:
        if n.startswith('Cover'):
            R.num(n+' thickness',r['ct'],span(n,2),0.005,cite)
            R.true(n+' OD/bore',bool(cylinders(fs[n],r['cd'])) and bool(cylinders(fs[n],r['bore2'])),cite)
    return R
