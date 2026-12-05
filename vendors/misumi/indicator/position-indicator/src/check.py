"""Catalogue checks for every indicator, bore and reducing-collar row."""
from runtime.check import Rows, run_measure, cyl_groups, find_key
from runtime.sc import slug
from .indicator import effective_nose_chamfer


def _faces(reply):
    return reply['faces'] if isinstance(reply, dict) else reply[0]['faces']


def check(s, sc, out):
    pre = run_measure(sc, [dict(command='inspect.measure',params={})],out,slug(s.code)+'.pre')[0]
    bodies = pre['bodies']
    names = ['Housing (appearance, approximate)','Collar','Locating pin']
    if s.sleeve:
        names.append('Reducing sleeve')
    R = Rows()
    src = s.row['source'] + ' p.' + s.row['page']
    R.eq('Closed bodies',len(names),sum(bool(b['closed']) for b in bodies),src)
    selected = {}
    for name in names:
        hits = [b for b in bodies if b['name']==name or b['name'].endswith('/'+name)]
        R.eq(name+' body count',1,len(hits),src)
        if len(hits)==1:
            selected[name]=hits[0]
    if len(selected)!=len(names):
        return R
    cmds = [dict(command='model.faces',params={'body': selected[n]['name']}) for n in names]
    cmds += [dict(command='model.threads',params={}),dict(command='component.metadata',params={'component':s.code}),dict(command='document.metadata',params={})]
    replies = run_measure(sc,cmds,out,slug(s.code))
    faces = {n:_faces(rep) for n,rep in zip(names,replies)}
    dims = [('Housing (appearance, approximate)', [('width',0),('height',1),('depth',2)]),('Collar',[('boss_diameter',0)]),('Locating pin',[('pin_diameter',0),('pin_length',2)])]
    for name, axes in dims:
        b=selected[name]
        for key,axis in axes:
            R.num(key,float(s.row[key]),b['bbox']['max'][axis]-b['bbox']['min'][axis],.005,src,'Catalogue envelope; decorative contour is not checked')
    h=selected[names[0]]['bbox']
    R.num('Shaft centre above bottom',float(s.row['bottom_offset']),-h['min'][1],.005,src)
    collar=selected['Collar']['bbox']
    R.num('Total depth',float(s.row['total_depth']),collar['max'][2],.005,src)
    R.num('Collar begins at housing front',float(s.row['depth']),collar['min'][2],.005,src)
    for name in names[:2]:
        g=cyl_groups(faces[name])
        axes=g.get(round(s.bore/2,3),[])
        R.true(name+' nominal shaft bore',any(abs(o[0])<.005 and abs(o[1])<.005 and abs(abs(a[2])-1)<1e-6 for o,a in axes),src)
    pin=selected['Locating pin']['bbox']
    R.num('Locating pin offset',float(s.row['pin_offset']),(pin['max'][1]+pin['min'][1])/2,.005,src)
    R.num('Locating pin centre X',0,(pin['max'][0]+pin['min'][0])/2,.005,src)
    R.num('Locating pin rear face',-float(s.row['pin_length']),pin['min'][2],.005,src)
    threads=replies[len(names)]['threads']
    R.eq('Set screw thread count',1,len(threads),src)
    R.true('Set screw thread designation',all(t['designation']==s.row['screw_thread'] for t in threads),src)
    # The radial pilot cylinder axis determines the printed axial screw station.
    radial=[(o,a) for os in cyl_groups(faces['Collar']).values() for o,a in os if abs(abs(a[1])-1)<1e-6]
    z=float(s.row['total_depth'])-float(s.row['screw_offset'])
    R.true('Set screw offset from front',any(abs(o[2]-z)<.005 for o,a in radial),src)
    if s.sleeve:
        r=s.sleeve; cs=r['source']+' p.'+r['page']
        b=selected['Reducing sleeve']['bbox']; g=cyl_groups(faces['Reducing sleeve'])
        R.num('CSE overall length',float(r['length']),b['max'][2]-b['min'][2],.005,cs)
        R.num('CSE outside diameter',float(r['diameter']),b['max'][0]-b['min'][0],.005,cs)
        R.true('CSE nominal bore',round(float(r['bore'])/2,3) in g,cs)
        cross=g.get(round(float(r['cross_diameter'])/2,3),[])
        R.true('CSE cross hole diameter and station',any(abs(abs(a[1])-1)<1e-6 and abs(o[0])<.005 and abs(o[2]-(float(s.row['total_depth'])-float(r['cross_offset'])))<.005 for o,a in cross),cs)
        # Full rotational chamfers are untouched by the cross hole. Their face
        # centroids are the area-weighted centroids of conical frusta.
        curved = [f for f in faces['Reducing sleeve'] if not f.get('plane_normal') and not f.get('cylinder')]
        ce=float(r['edge_chamfer']); cn=effective_nose_chamfer(r)
        outer=float(r['diameter'])/2; inner=float(r['bore'])/2
        z0=float(s.row['total_depth'])-float(r['length']); z1=float(s.row['total_depth'])
        frusta=[('CSE rear outer C0.2',z0,ce,outer-ce,outer),
                ('CSE rear bore C0.2',z0,ce,inner+ce,inner),
                ('CSE front bore C0.2',z1-ce,ce,inner,inner+ce),
                ('CSE nose C1.0',z1-cn,cn,outer,outer-cn)]
        R.eq('CSE conical chamfer face count',len(frusta),len(curved),cs)
        # A reduced nose chamfer keeps the printed row name and says what is built.
        reduced=f"reduced to C{cn:g}: {outer-inner:g} mm wall ({cs})" if cn<float(r['nose_chamfer']) else ''
        for label,start,length,r0,r1 in frusta:
            centroid=start+length*(r0+2*r1)/(3*(r0+r1))
            candidates=[f['centroid'][2] for f in curved if f.get('centroid')]
            got=min(candidates,key=lambda v:abs(v-centroid)) if candidates else None
            R.num(label+' frustum centroid',centroid,got,.0001,cs,reduced if label.startswith('CSE nose') else '')
    metadata=replies[len(names)+1]
    R.eq('Component part number',s.code,find_key(metadata,'part_number'),'-')
    R.eq('Design part number',s.code,find_key(replies[len(names)+2],'part_number'),'-')
    return R
