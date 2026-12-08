"""Catalogue-driven lead screw support bodies; Y is the shaft axis."""
import re
import math
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num

DATA = Path(__file__).resolve().parent.parent / 'data'
BASE_ROWS = {r['type'] + r['q']: {k: num(v) for k,v in r.items()} for r in read_csv(DATA / 'sizes.csv')}
PLATES = {r['q']: {k: num(v) for k,v in r.items()} for r in read_csv(DATA / 'plates.csv')}
ROWS = {}
for key, base in BASE_ROWS.items():
    for suffix in (('', '-CP', '-SET', '-CP-SET') if base['fixed'] else ('',)):
        d = dict(base, cp=int('CP' in suffix), assembly=int('SET' in suffix))
        d.update({'plate_'+k: v for k,v in PLATES[str(base['q'])].items() if isinstance(v,(int,float))})
        supported = BASE_ROWS[base['type'].replace('WZ','UZ')+str(base['q'])]
        d.update({'mate_'+k:v for k,v in supported.items() if isinstance(v,(int,float))})
        ROWS[(base['type']+'-CP'+str(base['q'])+('-SET' if 'SET' in suffix else '')) if 'CP' in suffix else key+suffix] = d
class CodeError(ValueError): pass
@dataclass
class Support:
    code: str
    d: dict
    @property
    def description(self):
        return 'MISUMI Economy lead screw support ' + self.code + '; internal bearings omitted; fixed-side opening (appearance, approximate).'

def parse(code):
    key = code.strip().upper()
    if key not in ROWS:
        raise CodeError('Unsupported type or bearing size; choose a catalogue support unit of size 8, 10, 12 or 15.')
    return Support(key, ROWS[key])

def geometry(d, name, body, parametric=False):
    """Numeric reference and parameter expressions share the same feature construction."""
    c=[]
    def add(cmd, **p): c.append({'command':cmd,'params':p})
    def expr(key, scale=1, offset=0):
        v=d[key]
        return v*scale+offset if isinstance(v,(int,float)) else f'({v}) * {scale} + {offset}'
    add('component.create', name=name)
    if 'J' in d:
        pts=[[expr('A',-.5),0],[expr('A',.5),0],[expr('A',.5),d['h']],[expr('C',.5),d['h']],[expr('C',.5),d['B']],[expr('C',-.5),d['B']],[expr('C',-.5),d['h']],[expr('A',-.5),d['h']]]
        add('sketch.create',plane={'origin':[0,expr('L',.5),0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name='Profile')
        add('sketch.line',points=pts,closed=True); add('sketch.finish')
        add('solid.extrude',distance=d['L'],name='Body',body_name=body)
        add('solid.cylinder',diameter=d['bore'],height=expr('L',1,2),base=[0,expr('L',-.5,-1),d['J']],axis='Y',operation='cut',targets=[body],name='Central opening')
        for i,sign in enumerate([-1,1]):
            add('solid.cylinder',diameter=d['d'],height=expr('h',1,2),base=[expr('F',sign*.5),0,-1],axis='Z',operation='cut',targets=[body],name=f'Mount {i}')
        add('browser.visibility',items=['Profile'],visible=False)
    else:
        # Flange circular outline with parallel flats B; boss D extends to overall L.
        add('solid.cylinder',diameter=d['A'],height=d['H'],base=[0,d['flange_start'],0],axis='Y',name='Flange',body_name=body)
        # Trim the circular flange at x = +/-B/2 using rectangular cutting profiles.
        for i,sg in enumerate([-1,1]):
            x0=expr('B',sg*.5); x1=expr('A',sg)
            add('sketch.create',plane={'origin':[0,expr('L',.5,1),0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name=f'Flat {i}')
            add('sketch.line',points=[[x0,expr('A',-1)],[x1,expr('A',-1)],[x1,d['A']],[x0,d['A']]],closed=True); add('sketch.finish')
            add('solid.extrude',distance=expr('L',1,2),operation='cut',targets=[body],name=f'Trim {i}')
            add('browser.visibility',items=[f'Flat {i}'],visible=False)
        add('solid.cylinder',diameter=d['D'],height=d['L'],base=[0,expr('L',-.5),0],axis='Y',operation='join',targets=[body],name='Boss')
        add('solid.cylinder',diameter=d['bore'],height=expr('L',1,2),base=[0,expr('L',-.5,-1),0],axis='Y',operation='cut',targets=[body],name='Central opening')
        for i,(sx,sz) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
            x=expr('C',sx/(8**.5)); z=expr('C',sz/(8**.5))
            add('solid.cylinder',diameter=d['d'],height=expr('L',1,2),base=[x,expr('L',-.5,-1),z],axis='Y',operation='cut',targets=[body],name=f'Mount {i}')
            add('solid.cylinder',diameter=d['d2'],height=d['cb'],base=[x,d['flange_start'],z],axis='Y',operation='cut',targets=[body],name=f'Counterbore {i}')
    if d['fixed'] or parametric:
        add('sketch.create',plane={'origin':[0,expr('L',-.5),0],'x_dir':[1,0,0],'y_dir':[0,0,-1]},name='Front thread points')
        for sign in (-1,1):
            if 'J' in d:
                point=[expr('tap_pitch',sign*.5),expr('tap_z',-1)]
            else:
                if parametric:
                    point=[f'{sign} * C / 2 * (sin(tap_angle))',f'{sign} * C / 2 * (cos(tap_angle))']
                else:
                    a=math.radians(d['tap_angle'])
                    point=[sign*d['C']/2*math.sin(a),sign*d['C']/2*math.cos(a)]
            add('sketch.point',point=point)
        add('sketch.finish')
        add('solid.hole',sketch='Front thread points',thread=d['thread'],depth=d['tap_depth'],targets=[body],name='Front tapped holes')
        add('browser.visibility',items=['Front thread points'],visible=False)
    return c

def dimensions(s):
    d=dict(s.d); d['bore']=d['E'] if 'UZ' in d['type'] else d['q']
    d['flange_start']=d['L']/2-d['H'] if d['fixed'] else -d['L']/2
    return d

def extras(d, parametric=False):
    c=[]
    def shifted(commands, prefix, dx=0, dy=0, dz=0):
        # Placement is appearance only. Local dimensions remain catalogue values.
        for cmd in commands:
            p=cmd['params']
            for key in ('name','body_name','sketch'):
                if key in p: p[key]=prefix+p[key]
            for key in ('targets','items'):
                if key in p: p[key]=[prefix+x for x in p[key]]
            points=[]
            if 'base' in p: points.append(p['base'])
            if isinstance(p.get('plane'),dict): points.append(p['plane']['origin'])
            for point in points:
                for i,delta in enumerate((dx,dy,dz)):
                    if delta: point[i]=point[i]+delta if isinstance(point[i],(int,float)) else f'({point[i]}) + {delta}'
        return commands
    if parametric or d['assembly']:
        mate={k.removeprefix('mate_'):v for k,v in d.items() if k.startswith('mate_')}
        mate['type']='UZ'; mate['fixed']=0
        mate['bore']=mate['E']; mate['thread']=d['thread']
        mate['flange_start']=f'-({mate["L"]}) / 2' if parametric else -mate['L']/2
        c+=shifted(geometry(mate,'Supported unit','Supported unit'), 'Set ', dx=150)
    if parametric or d['cp']:
        def add(command,**params): c.append({'command':command,'params':params})
        def v(k): return d['plate_'+k]
        def e(k,scale=1,offset=0):
            x=v(k); return x*scale+offset if isinstance(x,(int,float)) else f'({x}) * {scale} + {offset}'
        body='CP plate'
        add('component.create',name=body)
        if 'J' in d:
            add('sketch.create',plane={'origin':[0,-50,0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name='CP outline')
            add('sketch.line',points=[[e('width',-.5),0],[e('width',.5),0],[e('width',.5),v('T')],[e('width',-.5),v('T')]],closed=True)
            add('sketch.finish'); add('solid.extrude',distance=v('R'),name='CP body',body_name=body)
            z=e('H',1,9)
        else:
            add('solid.cylinder',diameter=v('A'),height=v('R'),base=[0,-70,0],axis='Y',name='CP body',body_name=body)
            for sign in (-1,1):
                add('sketch.create',plane={'origin':[0,-49,0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name=f'CP flat {sign}')
                add('sketch.line',points=[[e('B',sign*.5),e('A',-1)],[e('A',sign),e('A',-1)],[e('A',sign),v('A')],[e('B',sign*.5),v('A')]],closed=True)
                add('sketch.finish'); add('solid.extrude',distance=50,operation='cut',targets=[body],name=f'CP trim {sign}')
            z=0
        add('solid.cylinder',diameter=d['q'],height=e('R',1,2),base=[0,-71 if 'J' not in d else e('R',-1,-51),z],axis='Y',operation='cut',targets=[body],name='CP shaft opening')
        for sign in (-1,1):
            if 'J' in d:
                x=e('pitch',sign*.5); hz=9; front=e('R',-1,-50)
            else:
                angle=v('angle'); a=angle if isinstance(angle,str) else f'{angle} deg'   # a parameter name is already in degrees
                x=f'{sign} * ({v("pitch")}) / 2 * (sin({a}))' if parametric else sign*v('pitch')/2*math.sin(math.radians(angle))
                hz=f'{sign} * ({v("pitch")}) / 2 * (cos({a}))' if parametric else sign*v('pitch')/2*math.cos(math.radians(angle))
                front=-70
            add('solid.cylinder',diameter=v('mount_d'),height=v('R'),base=[x,front,hz],axis='Y',operation='cut',targets=[body],name=f'CP mount {sign}')
            add('solid.cylinder',diameter=v('cb_d'),height=v('cb_depth'),base=[x,front,hz],axis='Y',operation='cut',targets=[body],name=f'CP counterbore {sign}')
        # Lever and slit are appearance: their detailed profiles are not specified.
    return c

def commands(s):
    d=dimensions(s)
    c=geometry(d,s.code,s.code)+extras(d)
    c += [{'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description,'material':'S45C equivalent; black oxide'}}, {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]
    return c

def parse_build(code):
    s=parse(code); return s,commands(s)
