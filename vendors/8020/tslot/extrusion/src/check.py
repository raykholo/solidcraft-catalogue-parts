"""Catalogue checks. Area sanity tolerance is 5%; IX/IY tolerance is 8%.

Every printed dimension must be reproduced exactly and probed. Unresolved
printed constraints fail explicitly; raster-only rounds are not printed dimensions.

This band is deliberately retained even when a draft section fails it. Measured
rounds are not checked as published dimensions. No appearance detail is checked.
"""
import math
from runtime.check import Rows, run_measure, cyl_groups
from runtime.sc import slug
from . import profiles as pr


def check(e, sc, out):
    d=pr.section(e.profile);src=pr.ROWS[e.profile]['source']+' page '+pr.ROWS[e.profile]['page']
    cmds=[{'command':'inspect.measure','params':{}}, {'command':'model.faces','params':{'body':e.code}}]
    # Parallel slot mouth faces at mid lip, on each right-side slot.
    for off in pr.grid(d['h'],d['module']):
        pts=[[e.length_in*pr.INCH/2,(d['w']/2-d['lip']/2)*pr.INCH,(off+s*d['mouth']/2)*pr.INCH] for s in [-1,1]]
        cmds.append({'command':'inspect.measure','params':{'items':[{'type':'face','body':e.code,'point':p} for p in pts]}})
    mouth_count=len(cmds)-2
    probes=[]
    plane_probes=[]
    # Axial face probes at the middle of the cut. Section coordinates are YZ.
    # Use both opposing sides and every slot, rather than just the first slot.
    def pair(label, expected, a, b):
        probes.append((label,expected))
        cmds.append({'command':'inspect.measure','params':{'items':[
            {'type':'face','body':e.code,'point':[e.length_in*pr.INCH/2,x*pr.INCH,y*pr.INCH]}
            for x,y in (a,b)]}})
    def plane_pair(label, expected, a, b):
        # Bounded faces need not overlap. Measure their supporting planes from
        # native face centroids/normals, rather than the edge-to-edge distance.
        plane_probes.append((label, expected, a, b))
    for swap,extent,across in [(False,d['h'],d['w']),(True,d['w'],d['h'])]:
        def point(v,u): return (u,v) if swap else (v,u)
        for index,off in enumerate(pr.grid(extent,d['module'])):
            tag=f"{'horizontal' if swap else 'vertical'} slot {index+1}"
            floor=across/2-d['floor_depth']
            pair(tag+' opposing floor span',across-2*d['floor_depth'],point(-floor,off),point(floor,off))
            for side in (-1,1):
                # Between the mouth round and the roof round, on the lip flats.
                roof=d['floor_depth']-d['wall_end']
                u=off+d['mouth']/2+d['lip']*.65
                pair(tag+f' roof depth {side}',roof,point(side*across/2,u),point(side*(across/2-roof),u))
                local=dict(d,w=across,h=extent)
                outer,_,bottom=pr.slot_depth_points(local)
                first=pr.grid(extent,d['module'])[0]
                def place(p): return point(side*p[0],p[1]+off-first)
                plane_pair(tag+f' floor depth {side}',d['floor_depth'],place(outer),place(bottom))
    for label, expected, a, b in pr.printed_slot_pairs(d)+pr.diagonal_pairs(d):
        (plane_pair if label == 'wall_end' else pair)('printed '+label, expected, a, b)
    if e.profile == '3030':
        # Opposing concave cylindrical faces, picked at their diagonal midpoints.
        # Their separation follows the published diagonal, not polygon vertices.
        q=d['void_diagonal']/(2*math.sqrt(2))
        pair('central cavity diagonal',d['void_diagonal'],(-q,-q),(q,q))
    r=run_measure(sc,cmds,out,slug(e.code));m=r[0];R=Rows()
    R.eq('one body',1,m['body_count'],src)
    body=m['bodies'][0];bb=body['bbox'];R.true('closed solid',body['closed'],src)
    for i,(label,v) in enumerate([('cut length',e.length_in),('width',d['w']),('height',d['h'])]):
        R.num(label,v*pr.INCH,bb['max'][i]-bb['min'][i],.005,src)
    for i,res in enumerate(r[2:2+mouth_count]): R.num(f'slot mouth {i+1}',d['mouth']*pr.INCH,res.get('distance_mm'),.005,src)
    for (label,expected),res in zip(probes,r[2+mouth_count:]):
        R.num(label,expected*pr.INCH,res.get('distance_mm'),.005,src)
    faces=r[1]['faces'];g=cyl_groups(faces)
    for label,expected,a,b in plane_probes:
        selected=[]
        for p in (a,b):
            target=[e.length_in*pr.INCH/2,p[0]*pr.INCH,p[1]*pr.INCH]
            candidates=[f for f in faces if f.get('plane_normal') and f.get('centroid')]
            face=min(candidates,key=lambda f: math.dist(target,f['centroid'])) if candidates else None
            # A tangent-run midpoint is also its extruded planar face centroid.
            selected.append(face if face and math.dist(target,face['centroid'])<.005 else None)
        value=None
        if all(selected):
            f,gf=selected
            n=f['plane_normal']; other=gf['plane_normal']
            norm=math.sqrt(sum(x*x for x in n))
            if norm and abs(abs(sum(x*y for x,y in zip(n,other)))-1)<1e-6:
                value=abs(sum(n[i]*(gf['centroid'][i]-f['centroid'][i]) for i in range(3)))/norm
        R.num(label,expected*pr.INCH,value,.005,src)
    for x,y,dia in pr.bores(d):
        hits=[o for o,a in g.get(round(dia*pr.INCH/2,3),[]) if abs(o[1]-x*pr.INCH)<.01 and abs(o[2]-y*pr.INCH)<.01]
        R.true(f'bore at {x:g}, {y:g} inches',bool(hits),src)
    actual_area=body['volume_mm3']/(e.length_in*pr.INCH)
    R.num('cross-section area vs published',d['area']*pr.INCH**2,actual_area,.05*d['area']*pr.INCH**2,src)
    area,ix,iy=pr.properties(d)
    R.num('area vs constructed section',area*pr.INCH**2,actual_area,.001*area*pr.INCH**2,src)
    for label,value in [('ix',ix),('iy',iy)]:
        R.num(label+' vs published',d[label]*pr.INCH**4,value*pr.INCH**4,.08*d[label]*pr.INCH**4,src)
    return R
