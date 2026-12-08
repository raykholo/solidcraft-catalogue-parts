"""Generate the native parametric package from the family's catalogue tables.

One envelope/jaw topology; interface topology variants are suppressed by row.
Every row sets all geometric parameters, including inactive interface defaults.
"""
import argparse, csv, importlib, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.parametric import kit as pk
G=importlib.import_module('.'.join(HERE.parent.relative_to(ROOT).parts)+'.src.gripper')
PKG=HERE/HERE.parent.name
MODEL=HERE.parent.name+'.sc'

def outline_values(d):
    s=G.Gripper('Gripper',d)
    front=d['body_front'] if s.rotary else (G.JAW_DEPTH if s.moving else 0)
    v=dict(L=d['L'],W=d['W'],H=d['H'],front=front,travel=d['stroke'],opening=0,jaw_depth=G.JAW_DEPTH,carrier_top=d['carrier_top'],carrier_x=d['tool_offset_x'],carrier_d=d['carrier_diameter'] or d['W']*0.8)
    if s.moving:
        for owner in ('left','right'):
            hh=[h for h in s.holes if h['owner']==owner]
            for axis in ('x','y'):
                a=[h[axis] for h in hh];extra=G.EDGE_ALLOWANCE+(2 if axis=='y' else 0)
                v[owner+'_'+axis+'0']=min(a)-extra;v[owner+'_'+axis+'1']=max(a)+extra
    return v

def topology(h):
    return (h['label'],h['axis'],h['thread'] or '',h['owner'],bool(h['counterbore']),h['inward']<0)

def plan():
    models=G.MODELS;sample=G.Gripper('Gripper',models[0]);keys=[];samples={};data={}
    for d in models:
        s=G.Gripper('Gripper',d);data[d['key']]={topology(h):h for h in s.holes}
        for h in s.holes:
            key=topology(h)
            if key not in samples:keys.append(key);samples[key]=(d,h)
    # All interface positions/depths are row parameters; topology controls only
    # thread designation, orientation, owner and counterbore presence.
    values={d['key']:outline_values(d) for d in models}
    for i,key in enumerate(keys):
        for d in models:
            h=data[d['key']].get(key,samples[key][1]);v=values[d['key']]
            for col in ('x','y','z','depth','diameter','counterbore','counterbore_depth'):
                v[f'h{i}_{col}']=h[col] or (1 if col in ('diameter','counterbore','counterbore_depth') else 0)
    columns=list(values[models[0]['key']]);features=[];cmds=[]
    def add(command,**params):cmds.append(dict(command=command,params=params))
    def setrow(d):add('parameters.change',changes={k:str(v)+('' if k=='opening' else ' mm') for k,v in values[d['key']].items()})
    for k,v in values[models[0]['key']].items():add('parameters.add',name=k,expression=str(v),unit='' if k=='opening' else 'mm',comment='outline (appearance, approximate)' if k.startswith(('left_','right_')) or k=='jaw_depth' or k=='front' and not sample.rotary or k=='carrier_d' and not models[0]['carrier_diameter'] else 'catalogue table parameter')
    # Keep catalogue pipe-thread designations visible as text parameters too.
    # Metric threads already belong to the runtime's literal whitelist.
    for thread in sorted({h['thread'] for _,h in samples.values() if h['thread'] and h['thread'].startswith('G')}):
        add('parameters.add',name=thread,expression=thread,unit='text',comment='catalogue vacuum port thread')
    add('component.create',name='Gripper')
    def box(name,x0,x1,y0,y1,z0,z1):
        sk=name+' outline'
        add('sketch.create',plane=dict(origin=[0,0,z0],x_dir=[1,0,0],y_dir=[0,1,0]),name=sk)
        add('sketch.line',points=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],closed=True)
        add('sketch.finish');add('solid.extrude',distance=f'({z1})-({z0})',operation='new',body_name=name,name=name+' '+G.APPX)
        add('browser.visibility',items=[sk],visible=False)
    box('Housing','-L/2','L/2','-W/2','W/2','front','H')
    if sample.rotary:add('solid.cylinder',diameter='carrier_d',height='carrier_top-jaw_depth',base=['carrier_x',0,'jaw_depth'],axis='Z',operation='new',body_name='Rotary carrier',name='Rotary carrier '+G.APPX)
    if sample.moving:
        for owner,sign in [('left','-'),('right','+')]:
            shift=f'{sign} opening*travel/2'
            box(sample.body(owner),f'{owner}_x0 {shift}',f'{owner}_x1 {shift}',f'{owner}_y0',f'{owner}_y1',0,'jaw_depth')
    for i,key in enumerate(keys):
        d,h=samples[key];setrow(d);prefix=f'h{i}_';xyz=[prefix+a for a in ('x','y','z')]
        if h['owner'] in ('left','right'):xyz[0]+=(' - ' if h['owner']=='left' else ' + ')+'opening*travel/2'
        axis=h['axis'];positive=key[-1]
        direction=[0,0,0];ix='XYZ'.index(axis)
        direction[ix]=(-1 if positive else 1)
        name='Hole '+str(i);features.append(name)
        kw={'thread':h['thread']} if h['thread'] else {'diameter':prefix+'diameter'}
        if h['counterbore']:kw.update(type='counterbore',cb_diameter=prefix+'counterbore',cb_depth=prefix+'counterbore_depth')
        add('solid.hole',position=xyz,direction=direction,depth=prefix+'depth',targets=[sample.body(h['owner'])],name=name,**kw)
        add('timeline.suppress',feature=name,suppressed=True)
    setrow(models[0])
    rows=[]
    for d in models:
        v={'param:'+k:str(x)+('' if k=='opening' else ' mm') for k,x in values[d['key']].items()}
        v.update({'suppress:Hole '+str(i):key not in data[d['key']] for i,key in enumerate(keys)})
        rows.append((d['key'],v))
    return cmds,columns,features,rows

def rules(ids):
    return [{'id':'opening','name':'Drawn pose or full total travel','condition':{'type':'always'},'effect':{'type':'allow_parameter_values','parameter':'opening','expressions':['0']}}]

def write_package():
    PKG.mkdir(parents=True,exist_ok=True)
    for name in ('models','holes'):
        rows=list(csv.DictReader((HERE.parent/'data'/f'{name}.csv').open()))
        # Hole rows use a composite primary key; not needed for the resolver.
        if name=='holes':
            for i,r in enumerate(rows):r={'row':str(i),**r};rows[i]=r
        pk.write_csv(PKG/'tables'/f'{name}.csv',list(rows[0]),[list(r.values()) for r in rows])
    codes=[]
    for d in G.MODELS:
        for cable in (1,3,5):
            code=d['stem']+'-'+d['protocol']+'-L'+str(cable)
            for pose in ([0,1] if d['stroke'] else [0]):codes.append([code+(' OPEN' if pose else ''),d['key'],pose,code,'S1',d['page'],'needs_review'])
    pk.write_csv(PKG/'tables/codes.csv',['key','configuration','opening','part_number','source','page','status'],codes)
    text='format = "solidcraft-generator/2"\nid = "'+HERE.parent.name+'"\nname = "MISUMI Economy electric gripper"\nlicense = "CC0-1.0"\nmodel = "'+MODEL+'"\n[parameters]\nraw = { type = "text", min = 1, max = 128, escape = "[ -~]" }\nopening = { type = "int", min = 0, max = 1 }\n[[template]]\npattern = "{raw}"\n'
    for d in G.MODELS:text+='[rows."'+d['key']+'"]\nsource = "S1"\npage = "'+d['page']+'"\nstatus = "needs_review"\n'
    (PKG/'generator.toml').write_text(text)

def build():
    cmds,columns,features,rows=plan()
    pk.build_model(PKG,MODEL,cmds,columns,features,rows,rules,rows[0][0])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--package-only',action='store_true');args=ap.parse_args()
    write_package()
    if not args.package_only:build()
