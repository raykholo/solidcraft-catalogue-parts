"""Measure the selected catalogue row; appearance geometry is excluded."""
import math
from runtime.check import Rows,run_measure,cyl_groups
from runtime.sc import slug

# ISO 261 coarse pitches (mm) for the journal sizes in this catalogue.
ISO_COARSE={3:0.5,4:0.7,5:0.8,6:1.0,8:1.25,10:1.5,12:1.75,14:2.0,16:2.0,20:2.5}

def faces(reply):
    if isinstance(reply,list):reply=reply[0]
    return reply['faces']

def check(s,sc,out):
    r=s.row;cite=f"{r['source']} p.{r['page']}";code=getattr(s,'model_code',s.code)
    shaft=code+' shaft';count=2 if r['type']=='E-KLR' else 1
    bodies=[shaft]+[f'{code} nut {i+1}' for i in range(count)]
    if r['collar_L']:bodies.append(code+' collar')
    commands=[dict(command='inspect.measure',params={})]+[dict(command='model.faces',params=dict(body=b)) for b in bodies]
    commands.append(dict(command='model.threads',params={}))
    result=run_measure(sc,commands,out,slug(s.code));m=result[0];R=Rows()
    R.eq('Catalogue shaft, nut and accessory body count',len(bodies),m['body_count'],cite)
    R.true('Catalogue length range',r['lmin']<=s.L<=r['lmax'],cite)
    measured={b['name']:b for b in m['bodies']}
    # Inserted bodies may carry the component-qualified name; match the stable suffix.
    def body(name):
        return next(b for n,b in measured.items() if n==name or n.endswith('/'+name) or n.endswith('::'+name))
    for name in bodies:R.true('Closed '+name,body(name)['closed'],cite)
    sh=body(shaft);bb=sh['bbox']
    R.num('Shaft overall length',s.L,bb['max'][0]-bb['min'][0],.005,cite)
    sf=faces(result[1]);groups=cyl_groups(sf)
    for key in ['D','support_D','fixed_D','tip_D','groove_D','step_D']:
        if r[key]:R.true('Shaft diameter '+key,round(r[key]/2,3) in groups,cite)
    planes=[f['centroid'][0] for f in sf if f.get('plane_normal') and abs(f['plane_normal'][0])>.999]
    end=s.L-r['fixed_L']-r['tip_L']-r['step_L']
    for label,x in [('Support shoulder',r['support_L']),('Main shoulder',end),('Tip shoulder',s.L-r['tip_L'])]:
        if x>0:R.true(label+' axial position',any(abs(v-x)<.005 for v in planes),cite)
    if r['support_L']:
        for label,x in [('Groove start',r['groove_end']-r['groove_W']),('Groove end',r['groove_end'])]:
            R.true(label,any(abs(v-x)<.005 for v in planes),cite)
    for i in range(count):
        name=bodies[i+1];b=body(name);bb=b['bbox'];nf=faces(result[i+2]);ng=cyl_groups(nf)
        for label,key,axis in [('Nut length','nut_length',0),('Flange width','W',1),('Flange height','H',2)]:
            R.num(f'Nut {i+1} '+label,r[key],bb['max'][axis]-bb['min'][axis],.005,cite)
        R.true('Nut barrel diameter',round(r['N']/2,3) in ng,cite)
        holes=ng.get(round(r['hole']/2,3),[])
        axes=[]
        for origin,axis in holes:
            if abs(axis[0])>.999 and not any(math.dist(origin[1:],p)<.005 for p in axes):axes.append(origin[1:])
        R.eq('Mounting hole count',r['holes'],len(axes),cite)
        for yz in axes:R.num('Mounting hole PCD',r['PCD'],2*math.hypot(*yz),.005,cite)
        if r['cb_D']:R.true('Counterbore diameter',round(r['cb_D']/2,3) in ng,cite)
        xs=[f['centroid'][0] for f in nf if f.get('plane_normal') and abs(f['plane_normal'][0])>.999]
        x0=bb['min'][0]
        off=r['flange_offset'] if (i==0)!=s.reverse else r['nut_length']-r['flange_offset']-r['T']
        for x in [x0+off,x0+off+r['T']]:R.true('Flange face position / thickness',any(abs(v-x)<.005 for v in xs),cite)
    if r['step_L']:
        shoulder=s.L-r['fixed_L']-r['tip_L']
        R.true('Miniature enlarged step length',any(abs(v-shoulder)<.005 for v in planes),cite)
    for label,width,length,xc in ([('End wrench flats',r['flat_W'],r['flat_L'],end+r['step_L']-r['flat_L']/2)] if r['flat_W'] else []) + ([('Centre wrench flats',r['center_W'],r['center_L'],r['support_L']+(end-r['support_L'])/2)] if r['center_W'] else []):
        flatfaces=[f for f in sf if f.get('plane_normal') and abs(f['plane_normal'][1])>.999 and abs(f['centroid'][0]-xc)<.005]
        R.eq(label+' face count',2,len(flatfaces),cite)
        if len(flatfaces)==2:R.num(label+' across flats',width,abs(flatfaces[0]['centroid'][1]-flatfaces[1]['centroid'][1]),.005,cite)
    if r['collar_L']:
        cb=body(code+' collar')['bbox'];cg=cyl_groups(faces(result[len(bodies)]))
        R.num('Accessory collar length',r['collar_L'],cb['max'][0]-cb['min'][0],.005,cite)
        for key in ['collar_D','collar_bore']:R.true('Accessory '+key,round(r[key]/2,3) in cg,cite)
    threads=result[-1]['threads']
    designation=f"M{r['fixed_D']:g}x{r['thread_pitch']:g}"
    # SolidCraft names an ISO coarse thread without its pitch (M3x0.5 is reported as M3).
    names={designation.lower()}
    if ISO_COARSE.get(float(r['fixed_D']))==float(r['thread_pitch']):names.add(f"m{r['fixed_D']:g}")
    matches=[t for t in threads if t['designation'].lower().replace('×','x').replace(' ','') in names]
    R.true('Fixed journal thread '+designation,bool(matches),cite)
    R.true('Catalogue external thread length',any(abs(abs(t['end']-t['start'])-r['thread_L'])<.005 for t in matches),cite)
    return R
