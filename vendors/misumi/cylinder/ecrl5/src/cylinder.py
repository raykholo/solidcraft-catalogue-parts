"""Catalogue-driven retracted electric-cylinder envelope; axis Z, front face Z=0."""
from dataclasses import dataclass
from pathlib import Path
import csv,re
from math import sqrt

DATA=Path(__file__).resolve().parents[1]/'data'
def rows(name):
    with (DATA/name).open() as f: return list(csv.DictReader(f))
D=rows('dimensions.csv')[0]
E={k:float(v) if k not in ('source','page','status') else v for k,v in rows('envelope.csv')[0].items()}
L={int(r['stroke']):float(r['length']) for r in rows('strokes.csv')}
B={k:float(v) if k not in ('source','page','status') else v for k,v in rows('base.csv')[0].items()}
M={int(r['stroke']):r for r in rows('mounting.csv')}
T={k:float(v) if k not in ('source','page','status') else v for k,v in rows('details.csv')[0].items()}

def base_holes(s):
    row=dict(M[s.stroke])
    if s.direction=='BM': row['pitches']=str(int(row['pitches'])-1)
    rear=-(B['front_datum']+float(row['a'])+float(row['pitches'])*B['longitudinal_pitch'])
    zs=[rear+i*B['longitudinal_pitch'] for i in range(int(row['pitches'])+1)]
    zs.append(-B['front_datum'])
    return [(x,z) for z in zs for x in (-B['hole_pitch']/2,B['hole_pitch']/2)]
FOLD={k:float(v) for table in ('folded.csv','motor-appearance.csv') for k,v in rows(table)[0].items() if k not in ('source','page','status')}
MOTOR={r['motor']:dict(r,plate_width=next(p['plate_width'] for p in rows('motor-plate.csv') if p['motor']==r['motor'])) for r in rows('motor.csv')}
FL={int(r['stroke']):float(r['length']) for r in rows('folded-strokes.csv')}
SENSOR=rows('sensor.csv')[0]
class CodeError(ValueError): pass
@dataclass
class Cylinder:
    code:str
    stroke:int
    lead:int
    motor:str
    d:dict
    sensors:int=0
    direction:str="BC"
    @property
    def length(self): return (L if self.direction=='BC' else FL)[self.stroke]
    @property
    def description(self):
        return self.code+'; retracted electric cylinder; motor sold separately. Body envelope (appearance, approximate); internals and thread helices omitted.'

def parse(code):
    code=code.strip().upper()
    gear='ECTLT' in D['model']; radial='ECRL' in D['model']
    pat=re.escape(D['model'])+r'-(\d{2})-S(\d+)-(BC|RC|BL|BR|BM)-'+(r'(RA[035])-' if gear else '')+r'([PM]\d+W|Z)-'+('' if radial else r'(NA|FA|HA|GD)-')+r'C([0-3])'
    m=re.fullmatch(pat,code)
    if not m: raise CodeError('Expected catalogue ordering fields: model-lead-Sstroke-direction-'+('reducer-' if gear else '')+'motor-'+('' if radial else 'mount-')+'Csensors')
    g=list(m.groups()); lead,stroke,direction=g[:3]; tail=g[3:]
    if gear and tail.pop(0)!='RA0': raise CodeError('Reducer geometry is unsupported; select RA0 (no reducer)')
    motor=tail.pop(0); mount=tail.pop(0) if not radial else 'NA'; sensors=tail.pop(0)
    if lead not in D['leads'].split('|'): raise CodeError('Lead is not offered for this model')
    if int(stroke) not in L: raise CodeError('Stroke must be a listed 50 mm increment')
    if direction not in (('BC','BL','BR','BM') if radial else ('BC','RC')): raise CodeError('Motor direction is not offered by this family')
    if motor=='Z': raise CodeError('Customized motor requires unpublished installation dimensions')
    if motor[1:-1] not in D['powers'].split('|') or (motor=='M2000W'): raise CodeError('Motor power/brand combination is not offered')
    integral=float(D['mount_thread'])==0
    if mount!=('FA' if integral else 'NA'): raise CodeError('Accessory mounting geometry is unsupported')
    return Cylinder(code,int(stroke),int(lead),motor,{k:float(v) if k not in ('model','leads','powers','source','page','status') else v for k,v in D.items()},int(sensors),direction)

def commands(s):
    d=s.d; c=[]
    def add(cmd,**p): c.append({'command':cmd,'params':p})
    w=d['width']; nose=d['nose']; body=s.length-nose
    h=E['height']; bottom=-E['axis_height']
    add('component.create',name=s.code)
    # Front dimensions belong to the end block, not to the base section.
    # Axial cap length and channel wall thickness are appearance only.
    cap=d['mount_depth']+d['pilot_length']
    add('solid.box',length=E['front_width'],width=E['front_height'],height=cap,corner=[-E['front_width']/2,bottom,-cap],name='Front block (appearance, approximate)',body_name=s.code)
    add('solid.box',length=B['width'],width=B['height'],height=body-cap,corner=[-B['width']/2,bottom,-body],name='Base channel (appearance, approximate)',body_name='Base')
    wall=(B['width']-B['hole_pitch'])/2
    for sign in (-1,1):
        x=-B['width']/2 if sign<0 else B['width']/2-wall
        add('solid.box',length=wall,width=h-B['height'],height=body-cap,corner=[x,bottom+B['height'],-body],name='Channel wall (appearance, approximate)',body_name=f'Channel wall {sign}')
    for i,(x,z) in enumerate(base_holes(s)):
        add('solid.hole',position=[x,bottom+B['height'],z],direction=[0,-1,0],diameter=B['hole_diameter'],depth=B['height'],targets=['Base'],name=f'Base through hole {i+1}')
    # Rear bracket and moving slide are distinct from the open base channel.
    add('solid.box',length=E['front_width'],width=E['front_height'],height=T['slide_length'],corner=[-E['front_width']/2,bottom,-body],name='Rear bracket (appearance, approximate)',body_name='Rear bracket')
    add('solid.box',length=T['slide_width'],width=h-B['height'],height=T['slide_length'],corner=[-T['slide_width']/2,bottom+B['height'],-body+T['slide_length']],name='Slide block (appearance, approximate)',body_name='Slide block')
    # The two locating holes are on the base centreline, 100 mm apart.
    for i in range(2):
        add('solid.hole',position=[0,bottom,-B['front_datum']-T['dowel_offset']-i*T['dowel_pitch']],direction=[0,1,0],diameter=T['dowel_diameter'],depth=T['dowel_depth'],targets=['Base'],name=f'Dowel H7 {i+1}')
    add('solid.cylinder',diameter=d['pilot'],height=d['pilot_length'],base=[0,0,0],axis='Z',name='Pilot',body_name='Pilot')
    add('solid.cylinder',diameter=d['rod'],height=nose-d['tip']-d['pilot_length'],base=[0,0,d['pilot_length']],axis='Z',name='Push rod',body_name='Push rod')
    add('solid.cylinder',diameter=d['tip_diameter'],height=d['tip'],base=[0,0,nose-d['tip']],axis='Z',name='Rod end (thread helix omitted)',body_name='Rod end')
    if E['flange_width']:
        t=E['flange_thickness']
        add('solid.box',length=E['flange_width'],width=E['flange_height'],height=t,corner=[-E['flange_width']/2,-E['flange_height']/2,-t],name='Front flange',body_name='Front flange')
        for x in (-E['hole_x']/2,E['hole_x']/2):
            for y in (-E['hole_y']/2,E['hole_y']/2):
                add('solid.hole',position=[x,y,0],direction=[0,0,-1],diameter=E['hole_diameter'],depth=t,targets=['Front flange'],name=f'Flange hole {x:g} {y:g}')
    else:
        from math import sqrt
        pitch=E['mount_pcd']/sqrt(2) if E['mount_pcd'] else d['mount_pitch']
        for x in (-pitch/2,pitch/2):
            for y in (-pitch/2,pitch/2):
                add('solid.hole',position=[x,y,0],direction=[0,0,-1],thread=f"M{d['mount_thread']:g}",depth=d['mount_depth'],targets=[s.code],name=f'Mount {x:g} {y:g}')
    # Switch locations are adjustable; placement and contours are appearance only.
    for i in range(s.sensors):
        add('solid.box',length=float(SENSOR['width']),width=float(SENSOR['height']),height=float(SENSOR['length']),corner=[-float(SENSOR['width'])/2,bottom+h,-body+(i+1)*body/4],name=f'Sensor {i+1} (appearance, approximate)',body_name=f'Sensor {i+1}')
    c.extend(motor_commands(s))
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material='Aluminum alloy; chrome plated S45C rod')
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return c

def parse_build(code):
    s=parse(code); return s,commands(s)

def motor_geometry(s):
    """Mount interface; cover contour and axial thickness are appearance only."""
    from math import sqrt
    m=MOTOR[s.motor]; f=FOLD; body=s.length-s.d['nose']
    x=y=0.0
    if s.direction=='BL': x=-f['motor_offset_reference']
    if s.direction=='BR': x=f['motor_offset_reference']
    if s.direction in ('BM','RC'):
        top=E['front_height']-E['axis_height'] if 'front_height' in E else E['height']-E['axis_height']
        y=-f['motor_offset_reference']
    # A direct motor faces away from the rod; folded motors face the rod.
    z=-body if s.direction=='BC' else -body+f['cover_depth']
    return x,y,z,m

def motor_commands(s):
    x,y,z,m=motor_geometry(s); f=FOLD; c=[]
    def add(command,**params): c.append(dict(command=command,params=params))
    thickness=f['mount_depth']; width=float(m['plate_width'])
    if s.direction!='BC':
        if s.direction in ('BL','BR'):
            lo=min(-E['front_width']/2,x-width/2)
            corner=[lo,-E['axis_height'],-(s.length-s.d['nose'])]
            dims=[f['side_span'],f['side_height'],f['cover_depth']]
        else:
            top=E['height']-E['axis_height']
            corner=[-f['cover_width']/2,top-f['down_span'],-(s.length-s.d['nose'])]
            dims=[f['cover_width'],f['down_span'],f['cover_depth']]
        add('solid.box',length=dims[0],width=dims[1],height=dims[2],corner=corner,name='Belt cover (appearance, approximate)',body_name='Belt cover')
    if s.direction!='BC' and f['bracket_pitch']:
        for i,(dx,dy) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
            add('solid.cylinder',base=[dx*f['bracket_pitch']/2,dy*f['bracket_pitch']/2,z-f['bracket_depth']],axis='Z',diameter=f['bracket_thread'],height=f['bracket_depth'],operation='cut',targets=['Belt cover'],name='Belt bracket thread '+str(i+1))
    add('solid.box',length=width,width=width,height=thickness,corner=[x-width/2,y-width/2,z],name='Motor mount (appearance, approximate)',body_name='Motor mount')
    add('solid.hole',position=[x,y,z+thickness],direction=[0,0,-1],diameter=float(m['bore']),depth=thickness,targets=['Motor mount'],name='Motor locating bore')
    # Catalogue motor interface: nominal tapped diameter and PCD (S2 motor table).
    # Nominal cylinders match the declared thread-helix omission, as in mche14.
    pitch=float(m['pcd'])/sqrt(2)
    for i,(dx,dy) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
        add('solid.cylinder',base=[x+dx*pitch/2,y+dy*pitch/2,z],axis='Z',diameter=float(m['thread']),height=thickness,operation='cut',targets=['Motor mount'],name='Motor interface M'+m['thread']+' thread '+str(i+1))
    return c
