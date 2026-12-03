"""Measure published envelope, mounting and supported-seat dimensions for every row."""
from runtime.check import Rows, run_measure
from runtime.sc import slug

def check(s, sc, out):
    d=s.d
    r=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}}],out,slug(s.code))
    m=r[0]; b=m['bodies'][0]; bb=b['bbox']; f=r[1]['faces']; R=Rows()
    R.eq('assembly body count',1+int(d['cp'])+int(d['assembly']),m['body_count'],'S1')
    R.true('closed support body',b['closed'],'S1')
    square='J' in d
    for axis,key in [(0,'A' if square else 'B'),(1,'L'),(2,'B' if square else 'A')]:
        R.num('envelope '+key,d[key],bb['max'][axis]-bb['min'][axis],.005,'S1 '+str(d['page']))
    cyl=[x['cylinder'] for x in f if x.get('cylinder')]
    mounts=[x for x in cyl if abs(x['radius']-d['d']/2)<.0005 and abs(abs(x['axis'][2 if square else 1])-1)<1e-6]
    R.eq('mounting hole count',2 if square else 4,len(mounts),'S1')
    if square:
        for x in mounts: R.num('mounting half pitch F/2',d['F']/2,abs(x['origin'][0]),.005,'S1')
        planes=[x['centroid'] for x in f if x.get('plane_normal') and abs(abs(x['plane_normal'][0])-1)<1e-6]
        R.true('neck width C',any(abs(abs(x[0])-d['C']/2)<.005 for x in planes),'S1')
    else:
        for x in mounts:
            o=x['origin']; R.num('mounting PCD C',d['C'],2*(o[0]**2+o[2]**2)**.5,.005,'S1')
        R.true('boss D',any(abs(x['radius']-d['D']/2)<.0005 for x in cyl),'S1')
        R.true('counterbore d2',any(abs(x['radius']-d['d2']/2)<.0005 for x in cyl),'S1')
    if 'UZ' in d['type']:
        R.true('supported housing bore V',any(abs(x['radius']-d['E']/2)<.0005 and abs(abs(x['axis'][1])-1)<1e-6 for x in cyl),'S1')
    source='S1 '+str(d['page'])
    def plane_at(axis, value):
        return any(x.get('plane_normal') and abs(abs(x['plane_normal'][axis])-1)<1e-6 and abs(x['centroid'][axis]-value)<.005 for x in f)
    if square:
        R.true('shoulder height h',plane_at(2,d['h']),source)
        openings=[x for x in cyl if abs(x['radius']-(d['E'] if not d['fixed'] else d['q'])/2)<.0005 and abs(abs(x['axis'][1])-1)<1e-6]
        R.true('opening axis J',bool(openings) and all(abs(x['origin'][2]-d['J'])<.005 for x in openings),source)
    else:
        R.true('boss projection F',plane_at(1,d['L']/2-d['H'] if d['fixed'] else -d['L']/2+d['H']),source)
        R.true('flange shoulder H',plane_at(1,d['L']/2-d['H'] if d['fixed'] else -d['L']/2+d['H']),source)
        R.true('counterbore depth',plane_at(1,(d['L']/2-d['H'] if d['fixed'] else -d['L']/2)+d['cb']),source)
    threads=[t for t in r[2]['threads'] if t['designation']==d['thread']]
    R.eq('front tapped hole count',2 if d['fixed'] else 0,len(threads),source)
    if d['fixed']:
        import math
        if square:
            expected={(round(sign*d['tap_pitch']/2,3),round(d['tap_z'],3)) for sign in (-1,1)}
        else:
            a=math.radians(d['tap_angle'])
            expected={(round(sign*d['C']/2*math.sin(a),3),round(-sign*d['C']/2*math.cos(a),3)) for sign in (-1,1)}
        actual={(round(t['axis_point'][0],3),round(t['axis_point'][2],3)) for t in threads}
        R.true('front thread positions',actual==expected,source)
        # p.377 gives the front taps as "2-M4 Through": the thread runs through the material, so there is no
        # printed depth to check (the count and the positions above are the catalogue's statements).
    if d['cp']:
        plate=run_measure(sc,[{'command':'model.faces','params':{'body':'CP plate'}}],out,slug(s.code)+'-plate')[0]['faces']
        pc=[face['cylinder'] for face in plate if face.get('cylinder')]
        for label,key,count in [('CP shaft bore','q',1),('CP mounting holes','plate_mount_d',2),('CP counterbores','plate_cb_d',2)]:
            matches=[x for x in pc if abs(x['radius']-d[key]/2)<.0005 and abs(abs(x['axis'][1])-1)<1e-6]
            # features of equal printed diameter (size 8: shaft bore and counterbores are both 8) share their faces
            same=sum(n for k,n in (('q',1),('plate_mount_d',2),('plate_cb_d',2)) if abs(d[k]-d[key])<1e-9)
            R.eq(label,same,len(matches),'S2 p.378')
    if d['assembly']:
        mate=run_measure(sc,[{'command':'model.faces','params':{'body':'Set Supported unit'}}],out,slug(s.code)+'-mate')[0]['faces']
        R.true('SET supported housing bore',any(x.get('cylinder') and abs(x['cylinder']['radius']-d['mate_E']/2)<.0005 for x in mate),'S1')
    return R
