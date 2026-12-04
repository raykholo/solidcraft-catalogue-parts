"""Catalogue-only cam follower geometry; X is the stud axis."""
from dataclasses import dataclass
from pathlib import Path
import math
from runtime.table import read_csv, num

# ISO 261 coarse pitches: a coarse thread is designated without its pitch (M6, not M6x1), as SolidCraft names it.
COARSE={1.6:.35,2:.4,2.5:.45,3:.5,4:.7,5:.8,6:1,8:1.25,10:1.5,12:1.75,14:2,16:2,18:2.5,20:2.5,22:2.5,24:3,27:3,30:3.5}
def thread_designation(M,pitch):
    return 'M%g'%M+('' if not pitch or COARSE.get(M)==pitch else 'x%g'%pitch)
APP = {r['name']: num(r['value']) for r in read_csv(Path(__file__).resolve().parents[1] / 'data/appearance.csv')}
ROWS = {r['code']: r for r in read_csv(Path(__file__).resolve().parents[1] / 'data/sizes.csv')}
class CodeError(ValueError):
    pass
@dataclass
class Part:
    code: str
    row: dict
    def __getattr__(self, key):
        return self.row[key]
def parse(code):
    code = code.strip().upper()
    if code not in ROWS:
        raise CodeError('Unsupported catalogue selection or option; choose an available code from data/sizes.csv')
    return Part(code, {k: num(v) for k,v in ROWS[code].items()})
def commands(s):
    c=[]
    def add(command, **params): c.append(dict(command=command,params=params))
    def cylinder(d,h,x,body,name,op='new'):
        add('solid.cylinder',diameter=d,height=h,base=[x,0,0],axis='X',operation=op,**({'body_name':body} if op=='new' else {'targets':[body]}),name=name)
    add('component.create',name=s.code)
    # Separate concentric bodies retain the catalogue width B and assembled width B1.
    bore = s.d
    roller=s.code+' Roller'
    stud=s.code+' Stud'
    x0=(s.B1-s.B)/2
    outer_d=s.D+2*s.coating
    if s.crown:
        radius=s.D/2
        edge=radius-s.crown+math.sqrt(s.crown**2-(s.B/2)**2)
        add('sketch.create',plane='XY',name='Roller profile')
        add('sketch.line',points=[[x0,bore/2],[x0+s.B,bore/2],[x0+s.B,edge]])
        add('sketch.arc.three_point',start=[x0+s.B,edge],through=[x0+s.B/2,radius],end=[x0,edge])
        add('sketch.line',points=[[x0,edge],[x0,bore/2]])
        add('sketch.finish')
        add('solid.revolve',axis='x',name='Roller R500',body_name=roller)
    else:
        cylinder(outer_d,s.B,x0,roller,'Roller')
        cylinder(bore,s.B,x0,roller,'Roller bore','cut')
    if s.coating or s.D1:
        core=s.D1 if s.D1 else s.D
        cylinder(core,s.B,x0,roller,'Coating interface','cut')
        cylinder(core,s.B,x0,s.code+' Core','Core')
        cylinder(bore,s.B,x0,s.code+' Core','Core bore','cut')
    if s.kind=='bearing':
        # Internal ring split is not dimensioned: retain a nominal annular envelope.
        if s.B1>s.B:
            cylinder((s.row.get('a') or s.row.get('dr') or (s.D+s.d)/2),s.B1,0,s.code+' Inner ring (appearance, approximate)',s.code+' Inner ring (appearance, approximate)')
            cylinder(s.d,s.B1,0,s.code+' Inner ring (appearance, approximate)','Bore','cut')
            cylinder((s.row.get('a') or s.row.get('dr') or (s.D+s.d)/2),s.B,x0,roller,'Internal clearance (appearance, approximate)','cut')
    else:
        end=s.L if s.kind=='mini' else s.B1+s.L if s.kind=='rod' else (s.B1-s.B)/2+s.L
        cylinder(s.d,s.B1 if s.kind=='rod' else end,0,stud,'Stud')
        if s.kind=='rod':
            cylinder(s.M,s.L,s.B1,stud,'Threaded rod','join')
        if s.drive=='slot':
            add('solid.box',length=s.d*APP['slot_ratio'],width=s.d,height=s.d*APP['slot_ratio'],corner=[0,-s.d/2,-s.d*APP['slot_ratio']/2],operation='cut',targets=[stud],name='Straight slot (appearance, approximate)')
        elif s.drive=='hex':
            h=s.H or s.row.get('G') or s.d*APP['socket_ratio']
            # Across-flats H is published; recess depth is appearance only.
            rr=h/math.sqrt(3)
            add('sketch.create',plane='YZ',name='Drive socket')
            add('sketch.line',points=[[rr*math.cos(i*math.pi/3),rr*math.sin(i*math.pi/3)] for i in range(6)],closed=True)
            add('sketch.finish')
            add('solid.extrude',distance=h*APP['socket_depth_ratio'],operation='cut',targets=[stud],name='Hex socket depth (appearance, approximate)')
        if s.M:
            # Attach to the final stud face: drive cuts replace the original face.
            # Keep the selection on the threaded shank, clear of the roller.
            add('solid.thread',face=[end-s.thread_length/2,s.M/2,0],designation=thread_designation(s.M,s.pitch),extent='length',length=s.thread_length,**{'from':[end,s.M/2,0]},name='Stud cosmetic thread')
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material=s.material)
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return c
def parse_build(code):
    s=parse(code)
    return s,commands(s)
