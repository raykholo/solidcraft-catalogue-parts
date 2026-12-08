"""Catalogue-driven stop plates. Shaft axis Y; front face at Y=0."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
from .settings import KIND, TYPE
DATA=Path(__file__).resolve().parent.parent/'data'
ROWS={r['code']:{k:num(v) for k,v in r.items() if k not in ('code','source','page','status')} for r in read_csv(DATA/'sizes.csv')}
C={r['name']:num(r['value']) for r in read_csv(DATA/'drawing.csv')}
class CodeError(ValueError): pass
@dataclass
class Plate:
    code:str
    d:dict
    @property
    def description(self): return f'MISUMI Economy stop plate {self.code}. Black oxide. Lever contour, screws, retaining rings and bearing details (appearance, approximate).'
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError('Unsupported stop plate size, pitch or option: '+code)
    return Plate(code,ROWS[code])
def commands(s, dimensions=None, constants=None, body=None):
    d=s.d if dimensions is None else dimensions
    c=C if constants is None else constants
    name=body or s.code
    out=[]
    def add(cmd,**p): out.append(dict(command=cmd,params=p))
    def box(w,t,h,x,y,z,label,op=None):
        p=dict(length=w,width=t,height=h,corner=[x,y,z],name=label)
        if op:p.update(operation=op,targets=[name])
        else:p['body_name']=name
        add('solid.box',**p)
    def cyl(dia,t,x,y,z,label,op='cut',axis='Y'):
        p=dict(diameter=dia,height=t,base=[x,y,z],axis=axis,name=label)
        if op:p.update(operation=op,targets=[name])
        else:p['body_name']=name
        add('solid.cylinder',**p)
    add('component.create',name=name)
    if KIND in ('side-handle','top-handle','compact','square-support'):
        w=c['width'] if KIND=='square-support' else d['B']
        t=d['R'] if KIND=='square-support' else c['depth']
        h=d['T'] if KIND=='square-support' else (d['E']+d['P']+c['bottom'] if KIND=='compact' else d['A'])
        z=d['H']+c['mount_z'] if KIND=='square-support' else (h-d['E'])
        box(w,t,h,-w/2,0,0,'Plate')
        cyl(d['E'] if KIND=='square-support' else d['D'],t+2,0,-1,z,'Shaft bore')
        if KIND=='compact': holes=[(0,c['bottom'])];hd=c['mount_d']
        else:
            pitch=c['mount_pitch'] if KIND=='square-support' else d['C']
            hz=c['mount_z'] if KIND=='square-support' else c['bottom']
            holes=[(-pitch/2,hz),(pitch/2,hz)];hd=c['mount_d'] if KIND=='square-support' else d['d']
        for i,(x,hz) in enumerate(holes):
            cyl(hd,t+2,x,-1,hz,f'Mount {i}')
            if KIND=='square-support':cyl(c['cb_d'],c['cb_depth'],x,0,hz,f'Counterbore {i}')
        if KIND=='top-handle':
            box(w/2,t+2,c['slit'],-w/2,-1,z,'Clamp slit','cut')
            cyl(c['clamp_thread'],z,-d['G'],t/2,0,'Clamp tapped hole',axis='Z')
            cyl(c['clamp_clearance'],h-z,-d['G'],t/2,z+c['slit'],'Clamp clearance',axis='Z')
        else:
            box(c['slit'],t+2,h-z,-c['slit']/2,-1,z,'Clamp slit','cut')
            cyl(c['clamp_thread'],w+2,-w/2-1,t/2,h-d.get('G',c.get('upper_offset',0)),'Clamp tapped hole',axis='X')
        if KIND=='square-support':
            cyl(d['D']+2*c['step_radial'],t-c['rear_wall'],0,0,z,'Support recess')
            cyl(c['relief_d'],t+2,0,-1,h-c['relief_offset'],'Upper relief (appearance, approximate)')
        if KIND in ('side-handle','compact'):
            cyl(c['clamp_clearance'],w/2,-w/2,t/2,h-d['G'],'Clamp clearance',axis='X')
    elif KIND in ('round-square','indicator'):
        w=c['width'];h=c['height'];t=d['L'] if KIND=='indicator' else c['depth'];z=c['bore_z']
        box(w,t,h,-w/2,0,0,'Plate')
        cyl(d['E'] if KIND=='square-support' else d['D'],t+2,0,-1,z,'Shaft bore')
        for i,x in enumerate([-c['mount_pitch']/2,c['mount_pitch']/2]):
            cyl(c['clamp_thread'],t+2,x,-1,c['mount_z'],f'Mount clearance {i}')
            cyl(c['socket_d'],c['socket_depth'],x,0,c['mount_z'],f'Socket recess {i} (appearance, approximate)')
        cyl(c['aux_d'],t+2,0,-1,c['aux_z'],'Auxiliary hole')
        box(c['slit'],t+2,z,-c['slit']/2,-1,0,'Clamp slit','cut')
        # The transverse relief has no labelled radius: appearance only.
        box(c['relief_length'],t+2,c['relief_width'],0,-1,z,'Transverse relief (appearance, approximate)','cut')
        cyl(c['relief_width'],t+2,c['relief_length'],-1,z+c['relief_width']/2,'Relief end (appearance, approximate)')
        if KIND=='indicator':
            cyl(d['D1'],t-c['bearing_offset']-c['slit_end'],0,c['bearing_offset'],z,'Bearing seat depth (appearance, approximate)')
            cyl(d['D1']+c['groove_radial']*2,c['groove_width'],0,c['bearing_offset'],z,'Retaining ring groove (appearance, approximate)')
        cyl(c['clamp_thread'],w+2,-w/2-1,t/2,c['clamp_z'],'Clamp tapped hole',axis='X')
    else:
        # Circular flange; round-support and bearing types have parallel flats.
        dia=d['A'] if KIND!='round-bearing' else d['H']
        t=d['R'] if KIND=='round-support' else d['L'] if KIND=='round-bearing' else d['H']
        if KIND=='round-bearing':
            cyl(d['BD'],t,0,0,0,'Collar',None)
            cyl(dia,d['T'],0,t-d['T'],0,'Flange','join')
        else:
            cyl(dia,t,0,0,0,'Flange',None)
        if KIND in ('round-support','round-bearing'):
            w=d['B'] if KIND=='round-support' else d['W']
            for i,x in enumerate([w/2,-dia]):box(dia-w/2,t+2,dia,x,-1,-dia/2,f'Flat {i}','cut')
        if KIND=='round-flanged':
            # Rear flange remains circular; front boss is L wide and B high.
            for i,x in enumerate([d['L']/2,-dia]):box(dia-d['L']/2,t-d['T'],dia,x,0,-dia/2,f'Boss side {i}','cut')
            for i,hz in enumerate([d['B']/2,-dia]):box(dia,t-d['T'],dia-d['B']/2,-dia/2,0,hz,f'Boss end {i}','cut')
        cyl(d['E'] if KIND=='round-support' else d['D'],t+2,0,-1,0,'Shaft bore')
        if KIND=='round-support':
            cyl(d['C'],t-c['rear_wall'],0,0,0,'Support recess')
            for i,sign in enumerate([-1,1]):cyl(c['mount_d'],t+2,0,-1,sign*c['mount_pitch']/2,f'Mount {i}')
            for i,sign in enumerate([-1,1]):
                x=sign*c['mount_pitch']/2*d['sin_angle']; hz=sign*c['mount_pitch']/2*d['cos_angle']
                cyl(c['small_d'],t+2,x,-1,hz,f'Angular mount {i}')
                cyl(c['cb_d'],c['cb_depth'],x,0,hz,f'Angular counterbore {i}')
        if KIND=='round-bearing':
            cyl(d['BD'],d['T']-c['seat_lip'],0,t-d['T']+c['seat_lip'],0,'Bearing seat')
            cyl(d['BD']+2*c['groove_radial'],c['groove_width'],0,t-c['seat_lip'],0,'Retaining ring groove (appearance, approximate)')
        if KIND=='round-bearing':
            for i,x in enumerate([-d['F']/2,d['F']/2]):
                for j,z in enumerate([-d['P']/2,d['P']/2]):cyl(d['d'],t+2,x,-1,z,f'Mount {i} {j}')
        elif KIND=='round-flanged':
            # PCD pair at 15 degrees to vertical.
            for i,sign in enumerate([-1,1]):cyl(d['d'],t+2,sign*d['P']/2*c['sin_angle'],-1,sign*d['P']/2*c['cos_angle'],f'Mount {i}')
        else:
            for i,sign in enumerate([-1,1]):cyl(c['mount_d'],t+2,0,-1,sign*c['mount_pitch']/2,f'Mount {i}')
        if KIND!='round-flanged':box(c['slit'],t+2,dia/2,-c['slit']/2,-1,0,'Clamp slit','cut')
        if KIND=='round-flanged':
            box(d['L']/2,t-d['T'],c['slit'],-d['L']/2,0,0,'Horizontal clamp slit','cut')
            cyl(c['clamp_thread'],d['B'],d['L']/2-d['C'],(t-d['T'])/2,-d['B']/2,'Clamp tapped hole',axis='Z')
            cyl(c['clamp_clearance'],d['B']/2,d['L']/2-d['C'],(t-d['T'])/2,0,'Clamp clearance',axis='Z')
        else:
            cyl(c['clamp_thread'],dia+2,-dia/2-1,(t-c['rear_wall'])/2 if KIND=='round-support' else t/2,-d['G'] if KIND=='round-support' else dia/4,'Clamp tapped hole',axis='X')
    # The catalogue fixes the lever envelope; its contour and hub are approximate.
    if KIND=='top-handle':
        hx=-d['G']; hz=h; hy=t/2; direction=-1; top=True
    elif KIND=='round-flanged':
        hx=d['L']/2-d['C']; hz=d['B']/2; hy=(t-d['T'])/2; direction=1; top=True
    else:
        top=False; direction=-1
        hx=-w/2 if KIND in ('side-handle','compact','square-support','round-square','indicator') else -d['W']/2 if KIND=='round-bearing' else -d['B']/2
        hz=(h-d.get('G',c.get('upper_offset',0))) if KIND in ('side-handle','compact','square-support') else c['clamp_z'] if KIND in ('indicator','round-square') else -d['G'] if KIND=='round-support' else dia/4
        hy=t/2
    lever=s.code+' lever (appearance, approximate)'
    reach=c['handle_reach']; rise=c['handle_rise']; tip=c['handle_tip']; thick=c['handle_thickness']
    # Profile normal is -Y; positive extrusion ends at hy-thick/2.
    add('sketch.create',plane={'origin':[hx,hy+thick/2,hz], 'x_dir':[1,0,0], 'y_dir':[0,0,1]},name='Lever profile (appearance, approximate)')
    if top:
        points=[[0,0],[direction*thick,0],[direction*reach,c['handle_outer']], [direction*reach,rise],[0,c['handle_hub']]]
    else:
        points=[[0,0],[direction*c['handle_hub'],0],[direction*reach,rise],[direction*tip,rise],[direction*thick,thick],[0,thick]]
    add('sketch.line',points=points,closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=thick,name='Clamp lever (appearance, approximate)',body_name=lever)
    add('component.metadata.set',component=name,part_number=s.code,description=s.description,material='Aluminum alloy; black oxide' if KIND in ('indicator','round-square') else 'S20C equivalent; black oxide')
    add('document.metadata.set',values={'part_number':s.code,'description':s.description})
    return out
def parse_build(code):
    s=parse(code);return s,commands(s)
