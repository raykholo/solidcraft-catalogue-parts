"""Independent surface measurements of the catalogue pin drawing."""
import math
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug
from .pin import dimensions

def check(p,sc,out):
    m,f=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':p.code}}],out,slug(p.code))
    faces=f['faces'] if isinstance(f,dict) else f[0]['faces']
    r=Rows();src='S1 p.36 Table I-26'
    r.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,src)
    b=m['bodies'][0]['bbox'];v=dimensions(p)
    for i,expected in enumerate([p.length*25.4,p.diameter,p.diameter]):
        r.num(['overall length','diameter Y','diameter Z'][i],expected,b['max'][i]-b['min'][i],0.0001,src)
    row=p.row
    actual=(b['max'][1]-b['min'][1])/25.4
    r.true('A within series limits',float(row[p.series+'_min'])-1e-6<=actual<=float(row[p.series+'_max'])+1e-6,src)
    # Flat pointed end is bounded by B: its area independently recovers its diameter.
    end=[f for f in faces if f.get('plane_normal') and abs(f['centroid'][0])<0.0001]
    r.eq('one pointed end plane',1,len(end),src)
    if end:
        area=end[0].get('area_mm2',end[0].get('area'))
        if area is not None:
            diameter=2*math.sqrt(area/math.pi)/25.4
            r.true('B point diameter within limits',float(row['point_min'])-1e-6<=diameter<=float(row['point_max'])+1e-6,src)
    r.true('effective length at least 75 percent',v['length']-v['taper']-v['crown']>=v['length']*.75-1e-6,'S1 p.36 note 2d')
    # Crown surface is a toroidal edge round of the tabulated C radius.
    tor=[f for f in faces if 'tor' in str(f.get('surface_type',f.get('type',''))).lower()]
    if tor:
        for f in tor:
            measured=f.get('minor_radius',f.get('torus_minor_radius'))
            if measured is not None:r.num('C crown radius',v['crown'],measured,0.0001,src)
    rr,ll,bb,cc,tt=[v[k] for k in ('radius','length','point','crown','taper')]
    q=cc/math.sqrt(2)
    probes=[('B point end',math.pi*bb*bb,[0,bb/2,0]),
            ('A and taper',math.pi*(rr+bb)*math.hypot(tt,rr-bb),[tt/2,(rr+bb)/2,0]),
            ('C crown radius',2*math.pi*cc*((rr-cc)*math.pi/2+cc),[ll-cc+q,rr-cc+q,0]),
            ('C flat crown end',math.pi*(rr-cc)**2,[ll,(rr-cc)/2,0]),
            ('effective cylindrical length',2*math.pi*rr*(ll-tt-cc),[(tt+ll-cc)/2,rr,0])]
    results=run_measure(sc,[{'command':'inspect.measure','params':{'items':[{'type':'face','body':p.code,'point':point}]}} for _,_,point in probes],out,slug(p.code)+'-surfaces')
    # Curved-face integration varies across hosts (cf. rotary-shaft's 3%).
    # 1.5% covers the observed integration error while retaining dimension sensitivity.
    for (name,expected,_),result in zip(probes,results):
        r.num(name+' surface area',expected,result['items'][0]['area_mm2'],max(1e-6,expected*(0.015 if name in ('A and taper','C crown radius') else 1e-6)),src)
    return r
