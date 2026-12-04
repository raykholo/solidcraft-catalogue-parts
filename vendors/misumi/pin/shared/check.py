"""Catalogue checks shared by every table row; reference-only features are excluded."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from .pin import profile

def check(s, sc, out):
    results=run_measure(sc,[{'command':'inspect.measure','params':{}},
        {'command':'model.faces','params':{'body':s.code}},
        {'command':'model.threads','params':{}},
        {'command':'document.metadata','params':{}}],out,slug(s.code))
    m,fs,th,meta=results; r=Rows(); src=s.row['source']+' '+s.row['page']
    r.eq('one closed body',1,m['body_count'] if m['bodies'][0]['closed'] else 0,src)
    b=m['bodies'][0]; bb=b['bbox']; pts,arc=profile(s)
    xmax=arc[2][0] if arc else max(p[0] for p in pts)
    xmin=-s.ML if s.row['mount'] in ('threaded','fully-threaded','threaded-hex') else 0
    if s.row['tip']!='sphere' or s.row.get('sphere_radius_labelled')=='1':
        r.num('axial envelope',xmax-xmin,bb['max'][0]-bb['min'][0],.01,src)
    faces=fs['faces'] if isinstance(fs,dict) else fs[0]['faces']; groups=cyl_groups(faces)
    if s.L>s.C and s.D:
        r.true('catalogue mounting diameter D',round(s.D/2,3) in groups,src)
    if s.B and s.row['shape']=='round':
        r.true('catalogue locating diameter P',round(s.P/2,3) in groups,src)
    if s.T and s.H:
        r.true('catalogue shoulder diameter H',round(s.H/2,3) in groups,src)
    if s.row['shape']=='round' and s.row['mount']!='notched' and (s.D!=s.P or s.T):
        if s.L>s.C and s.D:
            cylinders=[f for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-s.D/2)<.005]
            r.true('mounting cylinder extent L and chamfer C',any(abs(f['centroid'][0]-(s.L+s.C)/2)<.01 for f in cylinders),src)
        if s.B:
            end_chamfer=s.C if s.row['tip']=='flat' else 0
            cylinders=[f for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-s.P/2)<.005]
            r.true('head cylinder extent B and shoulder location',any(abs(f['centroid'][0]-(s.L+s.T+(s.B-end_chamfer)/2))<.01 for f in cylinders),src)
    if s.T and s.H:
        cylinders=[f for f in faces if f.get('cylinder') and abs(f['cylinder']['radius']-s.H/2)<.005]
        r.true('shoulder axial thickness T',any(abs(f['centroid'][0]-(s.L+s.T/2))<.01 for f in cylinders),src)
    if s.row['mount']=='notched':
        r.true('mounting notch angle',any(f.get('plane_normal') and abs(abs(f['plane_normal'][0])-math.sin(math.radians(s.notch_angle)))<.001 for f in faces),src)
        r.true('mounting notch step position',any(f.get('plane_normal') and abs(abs(f['plane_normal'][0])-1)<.001 and abs(f['centroid'][0]-(s.L-s.G))<.01 for f in faces),src)
    if s.row['mount']=='eccentric':
        bores=groups.get(round(s.d/2,3),[])
        r.true('eccentric clearance axis offset',any(abs(origin[1]+s.G)<.005 for origin,axis in bores),src)
        r.true('eccentric counterbore diameter',round(s.d1/2,3) in groups,src)
    for name in ('L','B','E','A','R','T','P'):
        if name not in s.row['order'].split('|'):continue
        r.true(name+' satisfies cited ordering row',s.values[name]>=float(s.row.get(name+'_min') or 0) and (not s.row.get(name+'_max') or s.values[name]<=float(s.row[name+'_max'])),src)
    threads=th['threads']
    if s.row['mount']=='tapped':
        spans=[]
        for t in threads:
            if t['designation']!=f'M{s.M:g}': continue
            a=t['axis'][0]; x=t['axis_point'][0]
            spans.append(sorted([x+a*t['start'],x+a*t['end']]))
        r.true('catalogue tap designation and effective depth',any(abs(a)<.02 and abs(z-s.depth)<.02 for a,z in spans),src)
    if s.row['mount'] in ('threaded','fully-threaded','threaded-hex'):
        r.true('catalogue external thread designation and length',any(t['designation']==f'M{s.M:g}' and abs(abs(t['end']-t['start'])-s.ML)<.02 for t in threads),src)
    if s.row['mount'] in ('screw','screw-z'):
        r.true('clearance diameter',round(s.d/2,3) in groups,src)
        r.true('counterbore diameter',round(s.d1/2,3) in groups,src)
    # Surface area of the actual native tip jointly constrains its axial length,
    # radius or angle; reference diamond flanks are deliberately excluded.
    if s.row['shape']=='round' and (s.row['tip']!='sphere' or s.row.get('sphere_radius_labelled')=='1'):
        area=None;point=None
        if arc:
            point=[arc[1][0],arc[1][1],0]
            if s.row['tip'] in ('sphere','cap'):
                radius=s.P/2 if s.row['tip']=='sphere' else s.R
                area=2*math.pi*radius*(arc[2][0]-arc[0][0])
            elif s.row['tip']=='round-taper':
                theta=math.asin(s.E/s.R)
                area=2*math.pi*s.R*((s.P/2-s.R)*theta+s.R*math.sin(theta))
        elif s.row['tip']=='taper' and s.E:
            outer=s.P/2;inner=outer-s.E*math.tan(math.radians(s.A))
            point=[xmax-s.E/2,(outer+inner)/2,0]
            area=math.pi*(outer+inner)*math.hypot(s.E,outer-inner)
        if area is not None:
            result=run_measure(sc,[{'command':'inspect.measure','params':{'items':[{'type':'face','body':s.code,'point':point}]}}],out,slug(s.code)+'-tip')
            r.num('catalogue tip surface area',area,result[0]['items'][0]['area_mm2'],.02,src)
    r.eq('part number metadata',s.code,find_key(meta,'part_number'),src)
    r.eq('catalogue description metadata',s.description,find_key(meta,'description'),src)
    return r
