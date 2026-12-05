"""Check actual envelope, socket and thread surfaces against the selected catalogue rows."""
import math
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
from .screw import dimensions,POINT

def check(p,sc,out):
    m,f,t=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':p.code}},{'command':'model.threads','params':{}}],out,slug(p.code))
    faces=f['faces'] if isinstance(f,dict) else f[0]['faces'];v=dimensions(p)
    r=Rows();src='S1 p.32 Table I-24';b=m['bodies'][0]['bbox']
    r.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,src)
    for i,n in enumerate([p.length*25.4,p.diameter,p.diameter]):r.num(['L','D Y','D Z'][i],n,b['max'][i]-b['min'][i],0.0001,src)
    designation=f"{('#' if '/' not in p.size and p.size!='1' else '')}{p.size}-{p.thread['tpi']} {p.series}"
    r.true('catalogue thread designation',any(x['designation']==designation for x in t['threads']),'S1 p.12 Table I-1; p.33 note 7')
    planes=[f for f in faces if f.get('plane_normal')]
    bottom=[f for f in planes if abs(f['centroid'][0]-v['depth'])<0.0001 and abs(abs(f['plane_normal'][0])-1)<1e-6]
    optimum=float(POINT[p.size]['oval_optimum' if p.point=='oval' else 'cone_optimum' if p.point in ('cone','half-dog') else 'cup_optimum'])
    if p.length>=optimum:r.true('socket floor at catalogue engagement depth',bool(bottom),src)
    if p.drive=='hex':
        # Six flat recess walls, plane distance from axis = J/2.
        walls=[]
        for f in planes:
            n=f['plane_normal'];c=f['centroid']
            if abs(n[0])<1e-6 and 0<c[0]<v['depth']:
                distance=abs(n[1]*c[1]+n[2]*c[2]);walls.append(distance)
        r.eq('six hex socket flats',6,len(walls),src)
        for i,dist in enumerate(walls):r.num(f'J socket across flats {i+1}',v['socket'],dist*2,0.0001,src)
    if p.point=='half-dog':
        groups=cyl_groups(faces)
        r.true('P dog cylindrical diameter',round(v['dog'],3) in groups,src)
        shoulder=[f for f in planes if abs(f['centroid'][0]-(v['length']-v['dog_length']))<0.0001]
        # Q is independently measured from the dog cylinder face bounds when supplied.
        for f in faces:
            if abs(f.get('radius',-1)-v['dog'])<1e-6 and f.get('bbox'):
                bb=f['bbox'];r.num('Q dog length',v['dog_length'],bb['max'][0]-bb['min'][0],0.0001,src)
    rr,ll,bb=[v[k] for k in ('radius','length','tip')]
    probes=[]
    if p.point=='oval':
        # S1 p.32 Table I-24 R1: exact spherical cap, h = R1 - sqrt(R1^2-r^2).
        # Integral of 2*pi*y ds gives 2*pi*R1*h; no small-cap approximation.
        radius=v['oval'];h=radius-math.sqrt(radius*radius-rr*rr)
        theta=math.asin(rr/radius)/2
        probes.append(('R1 oval point',2*math.pi*radius*h,[ll-radius+radius*math.cos(theta),radius*math.sin(theta),0]))
    elif p.point=='cone':
        h=rr/math.tan(math.radians(v['angle']/2))
        probes.append(('Y cone angle',math.pi*rr*math.hypot(rr,h),[ll-h/2,rr/2,0]))
    elif p.point=='half-dog':
        dog=v['dog'];q=v['dog_length']
        probes.append(('P dog end',math.pi*dog*dog,[ll,dog/2,0]))
        probes.append(('Q dog cylinder',2*math.pi*dog*q,[ll-q/2,dog,0]))
    else:
        # The outer point cone independently checks the C rim/flat diameter.
        h=min(rr-bb,(ll-v['chamfer'])/4)
        if 'knurled' not in p.point:
            probes.append(('C point transition',math.pi*(rr+bb)*math.hypot(h,rr-bb),[ll-h/2,(rr+bb)/2,0]))
        if p.point=='flat':probes.append(('C flat end',math.pi*bb*bb,[ll,bb/2,0]))
    results=run_measure(sc,[{'command':'inspect.measure','params':{'items':[{'type':'face','body':p.code,'point':point}]}} for _,_,point in probes],out,slug(p.code)+'-points') if probes else []
    # Curved-face integration varies across hosts (cf. rotary-shaft's 3%).
    # 1.5% covers the observed integration error while retaining dimension sensitivity.
    for (name,expected,_),result in zip(probes,results):
        r.num(name+' surface area',expected,result['items'][0]['area_mm2'],max(1e-6,expected*(1e-6 if name in ('P dog end','C flat end') else 0.015)),src)
    return r
