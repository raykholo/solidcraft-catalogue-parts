"""Catalogue dimensions measured from the native model, never from vendor CAD."""
import math
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug

def check(s,sc,out):
    replies=run_measure(sc,[{'command':'inspect.measure','params':{}},{'command':'model.faces','params':{'body':s.code}},{'command':'model.threads','params':{}},{'command':'document.metadata','params':{}}],out,slug(s.code))
    R=Rows();m=replies[0];b=m['bodies'][0];bb=b['bbox'];src='S40 HTML '+str(s.row['page'])
    faces=replies[1]['faces'] if isinstance(replies[1],dict) else replies[1][0]['faces'];g=cyl_groups(faces)
    R.eq('one closed body',1,m['body_count'] if b['closed'] else 0,src)
    R.num('left end',s.xmin,bb['min'][0],.005,src)
    R.num('right end',s.xmax,bb['max'][0],.005,src)
    R.num('diameter D',s.D,bb['max'][1]-bb['min'][1],.005,src)
    def plane_at(x):
        for f in faces:
            normal = f.get('plane_normal')
            centroid = f.get('centroid')
            if normal is None or centroid is None:
                continue
            if abs(abs(normal[0])-1)<1e-6 and abs(centroid[0]-x)<.005:
                return True
        return False
    for i,(x,n,d) in enumerate(s.segments):
        R.true(f'section {i} nominal diameter {d:g}',round(d/2,3) in g,src)
        for end in (x,x+n):
            # A specified chamfer replaces the planar ring at the nominal radius.
            R.true(f'section {i} end plane {end:g}',plane_at(end),src)
    for i,(x,w,d,outer,label) in enumerate(s.grooves):
        R.true(f'{label} root diameter {d:g}',round(d/2,3) in g,'S40 HTML 625/627/636')
        R.true(f'{label} position {x:g}',plane_at(x),'S40 groove datum drawing')
        R.true(f'{label} width {w:g}: end {x+w:g}',plane_at(x+w),'S40 groove width table')
    for i,(x,n,bw,t,diam,label,angle) in enumerate(s.slots):
        a=math.radians(angle);normal=[0,-math.sin(a),math.cos(a)];offset=diam/2-t
        candidates=[]
        for f in faces:
            pn=f.get('plane_normal');c=f.get('centroid')
            if pn and c and abs(abs(sum(pn[k]*normal[k] for k in range(3)))-1)<1e-6 and x-.005<=c[0]<=x+n+.005:
                candidates.append(sum(c[k]*normal[k] for k in range(3)))
        R.true(f'{label} floor depth {t:g}',any(abs(v-offset)<.005 for v in candidates),'S40 keyway/flat table')
        # End walls may be absent for an open-ended keyway.
        R.true(f'{label} start position {x:g}',abs(x-s.xmin)<.005 or plane_at(x),'S40 alteration drawing')
        R.true(f'{label} length {n:g}',abs(x+n-s.xmax)<.005 or plane_at(x+n),'S40 alteration drawing')
        if label in ('KA','KB','KC','WKC','K','KZ','PKC','QKC'):
            transverse=[0,math.cos(a),math.sin(a)];offsets=[]
            for f in faces:
                pn=f.get('plane_normal');c=f.get('centroid')
                if pn and c and x-.005<=c[0]<=x+n+.005 and abs(abs(sum(pn[k]*transverse[k] for k in range(3)))-1)<1e-6:
                    offsets.append(sum(c[k]*transverse[k] for k in range(3)))
            R.true(f'{label} width {bw:g}',any(abs(v-bw/2)<.005 for v in offsets) and any(abs(v+bw/2)<.005 for v in offsets),'S40 keyway b table')
    threads=replies[2]['threads']
    for x,m,depth,label in s.taps:
        matching=[]
        for t in threads:
            if t['designation']!=f'M{m:g}':continue
            axis=t['axis'][0];a=t['axis_point'][0]+axis*t['start'];b0=t['axis_point'][0]+axis*t['end']
            matching.append(sorted((a,b0)))
        sign=1 if abs(x-s.xmin)<.005 else -1;expected=sorted((x,x+sign*depth))
        R.true(f'{label} M{m:g}, depth {depth:g}, position {x:g}',any(abs(a-expected[0])<.02 and abs(b0-expected[1])<.02 for a,b0 in matching),src)
    # Older releases report cylinders and planes but never cones; there the chamfer is found by position and area.
    cones=any(f.get('cone') for f in faces)
    for x,c,d,label in s.chamfers:
        lo,hi=min(x,x+c),max(x,x+c)
        if cones:
            # Specified chamfer creates a conical face whose axial centroid lies in its span.
            ok=any(f.get('cone') and f.get('centroid') is not None and lo-.005<=f['centroid'][0]<=hi+.005 for f in faces)
        else:
            # The 45 degree chamfer is then the face, neither cylinder nor plane, whose axial centroid lies strictly
            # inside its span and whose area is the frustum's, pi*(d-|c|)*|c|*sqrt(2).
            cone=math.pi*(d-abs(c))*abs(c)*math.sqrt(2)
            ok=any(not f.get('cylinder') and not f.get('plane') and f.get('centroid') is not None and f.get('area')
                   and lo+.01<f['centroid'][0]<hi-.01 and abs(f['area']-cone)<=.03*cone for f in faces)
        R.true(label+' conical face',ok,'S40 HTML 629/639 CD')
    R.eq('part number',s.code,find_key(replies[3],'part_number'),src)
    R.eq('catalogue tolerance and finish metadata',s.description,find_key(replies[3],'description'),src)
    if not(s.grooves or s.slots or s.taps or s.chamfers):
        v=sum(math.pi*d*d*n/4 for _,n,d in s.segments)
        R.num('nominal volume',v,b['volume_mm3'],v*.0005,src)
    return R
