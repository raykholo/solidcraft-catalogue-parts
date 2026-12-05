"""Table-driven geometry and ordering support for the Economy roller families.

Catalogue data live in each family's data directory. This module has no catalogue
size constants. Fractions in profiles are geometric constructions, not dimensions.
"""
from __future__ import annotations
import csv,json,math,re
from dataclasses import dataclass
from pathlib import Path
from runtime.check import Rows,run_measure,cyl_groups,find_key
from runtime.sc import slug

REFUSAL='No catalogue row for this code; unsupported sizes and options are refused'
APPX='(appearance, approximate)'

def table(folder):
    with (Path(folder)/'data/catalogue.csv').open() as f:
        return {r['key']:dict(r,d=json.loads(r['dimensions'])) for r in csv.DictReader(f)}

def appearance(folder):
    with (Path(folder)/'data/appearance.csv').open() as f:
        return {r['name']:float(r['value']) for r in csv.DictReader(f)}

@dataclass
class Part:
    code:str
    row:dict
    d:dict
    folder:Path

    @property
    def material(self):
        value=self.row['material']
        for flag in ('SP','SH'):
            if self.d.get(flag):value+=self.row[flag+'_text']
        return value

    @property
    def description(self):
        return 'MISUMI Economy '+self.code+'. Catalogue nominal geometry; balls, internals and undimensioned details '+APPX+'.'

    @property
    def source(self):return self.row['source']+' '+self.row['page']


def parse(folder,code,**opts):
    folder=Path(folder);rows=table(folder);code=code.strip().upper()
    if code in rows:
        row=rows[code];d=dict(row['d'])
        if opts:
            if row['kind']!='wide' or set(opts)!={'pitch_mm'} or opts['pitch_mm'] not in d['pitch_choices']:raise ValueError(REFUSAL)
            d['pitch']=opts['pitch_mm'];d['length']=d['length_p'+str(int(d['pitch']))]
        return Part(code,row,d,folder)
    if opts:raise ValueError(REFUSAL)
    family=folder.name
    if family=='placon-roller':
        m=re.fullmatch(r'(E-FFSSPH(?:40(?:-ESD)?|60B|60S|60-ESD|85))-(\d+)',code)
        if m and m[1] in rows:
            r=rows[m[1]];d=dict(r['d']);L=int(m[2])
            if str(L)!=m[2] or not d['min_length']<=L<=d['max_length']:raise ValueError(REFUSAL)
            d['length']=L;return Part(code,r,d,folder)
    if family in ('free-roller','sprocket-roller'):
        pat=(r'(E-R(?:10|30)SS?[ABC]\d+)-(\d+)-(\d+(?:\.\d+)?)-(\d+)((?:-[A-Z]+\d*)*)' if family=='free-roller' else r'(E-R(?:41|42|43|44|51)SS?\d+T\d+(?:X2)?)-(\d+)-(\d+(?:\.\d+)?)-(\d+)((?:-[A-Z]+\d*)*)')
        m=re.fullmatch(pat,code)
        if m:
            key=f'{m[1]}-{float(m[3]):g}-{int(m[4])}'
            r=rows.get(key)
            if r and m[2]==str(int(m[2])) and m[3]==f'{float(m[3]):g}' and m[4]==str(int(m[4])):
                d=dict(r['d']);L=int(m[2]);d['length']=L
                d.update(left=d.get('end',0),right=d.get('end',0),ML=0,MR=0,SP=0,SH=0)
                if not d['min_length']<=L<=d['max_length']:raise ValueError(REFUSAL)
                tokens=m[5].lstrip('-').split('-') if m[5] else []
                if len(tokens)!=len(set(tokens)):raise ValueError(REFUSAL)
                for token in tokens:
                    if token.startswith(('F','T')) and token[1:].isdigit():
                        if d.get('mode','B')!='B':raise ValueError(REFUSAL)
                        value=int(token[1:])
                        if str(value)!=token[1:] or not 10<=value<=6*d['d']:raise ValueError(REFUSAL)
                        d['left' if token[0]=='F' else 'right']=value
                    elif token in ('SP','SH') and family=='sprocket-roller':
                        if token=='SH' and not r['type'].endswith('SS'):raise ValueError(REFUSAL)
                        d[token]=1
                    elif token in ('ML','MR') and family=='free-roller' and d['mode']!='C':d[token]=1
                    else:raise ValueError(REFUSAL)
                return Part(code,r,d,folder)
    raise ValueError(REFUSAL)

class Scalar(float):
    """A numeric value carrying its parameter expression into the native model."""
    def __new__(cls,n,expr):
        o=super().__new__(cls,n);o.expr=expr;return o
    def op(self,b,s,fn):return Scalar(fn(float(self),float(b)),f'({self.expr} {s} {expression(b)})')
    def __add__(self,b):return self.op(b,'+',lambda a,b:a+b)
    def __radd__(self,b):return self+b
    def __sub__(self,b):return self.op(b,'-',lambda a,b:a-b)
    def __rsub__(self,b):return Scalar(float(b)-float(self),f'({expression(b)} - {self.expr})')
    def __mul__(self,b):return self.op(b,'*',lambda a,b:a*b)
    def __rmul__(self,b):return self*b
    def __truediv__(self,b):return self.op(b,'/',lambda a,b:a/b)
    def __neg__(self):return Scalar(-float(self),f'(-{self.expr})')

def root(v):
    return Scalar(math.sqrt(float(v)),f'sqrt({expression(v)})') if isinstance(v,Scalar) else math.sqrt(v)

def expression(v):return v.expr if isinstance(v,Scalar) else str(v)
def concrete(o):
    if isinstance(o,Scalar):return float(o)
    if isinstance(o,dict):return {k:concrete(v) for k,v in o.items()}
    if isinstance(o,list):return [concrete(v) for v in o]
    return o

def symbolic(o):
    if isinstance(o,Scalar):return o.expr
    if isinstance(o,dict):return {k:symbolic(v) for k,v in o.items()}
    if isinstance(o,list):return [symbolic(v) for v in o]
    return o

@dataclass
class Piece:
    name:str
    kind:str
    values:dict
    approximate:bool=False


def pieces(part,parametric=False):
    d={k:Scalar(v,k) if parametric and isinstance(v,(int,float)) else v for k,v in part.d.items()}
    ap=appearance(part.folder)
    if parametric:ap={k:Scalar(v,'app_'+k) for k,v in ap.items()}
    out=[];k=part.row['kind'];family=part.folder.name
    def cyl(name,D,L,x=0,y=0,z=0,axis='X',approx=False,**extra):
        out.append(Piece(name,'cylinder',dict(D=D,L=L,base=[x,y,z],axis=axis,**extra),approx))
    def box(name,L,W,H,x=0,y=0,z=0,approx=False):out.append(Piece(name,'box',dict(L=L,W=W,H=H,base=[x,y,z]),approx))
    def ball(name,diam,top,y=0,z=0):out.append(Piece(name,'ball',dict(D=diam,top=top,y=y,z=z),True))
    def holes(piece,P,a,n=2,axis='X',cb=0,Z=0):
        piece.values.update(P=P,a=a,n=n,cb=cb,Z=Z)
    if family=='ball-roller':
        tip=d.get('L1',d.get('F1',d.get('S',d.get('h1',0))))
        if k=='stud':
            h=d['h1']-d['F1'];B=d.get('B',0);D=d['D'];rear=d.get('D1',D)
            cyl('Housing',D,h-B,B)
            if B:
                flats=part.row['type'] in ('C-BCBE','E-BCBE','E-BCBHC','E-BCS')
                cyl('Rear shoulder',D if flats else rear,B,**({'flats':rear} if flats else {}))
            cyl('Stud',d['M'],d['h2'],-d['h2'],thread=d['M'])
            if d.get('W'):out[-1].values.update(slot_width=d['W'],slot_depth=d['W1'])
            if d.get('S') and d.get('V'):out[-1].values.update(socket=d['S'],socket_depth=d['V'])
            ball('Main ball',d['d'],d['h1'])
        elif k in ('round_screw','hex_screw','nut','screw_total'):
            h=d['H']-(d['h1'] if k=='screw_total' else 0)
            if k=='hex_screw':out.append(Piece('Housing','hex',dict(S=d['S'],L=h,base=[0,0,0])))
            else:cyl('Housing',d['D'],h)
            L=d.get('L',d.get('h2'));cyl('Stud',d['M'],L,-L,thread=d['M'])
            if d.get('slot'):out[-1].values.update(slot_width=d['B'],slot_depth=d['slot'])
            if k=='nut':out.append(Piece('Nut','hex',dict(S=d['nut_flats'],L=d['nut_thickness'],base=[-L*2/3,0,0],position_approx=True)))
            if d.get('a'):holes(out[0],d['P'],d['a'])
            ball('Main ball',d['d'],h+(d['h1'] if k=='screw_total' else d['L1']))
        elif k=='press':
            cyl('Housing',d['D1'],d['L'])
            cyl('Lip',d['D'],d['H'],d['L'])
            ball('Main ball',d['d'],d['L']+d['H']+d['L1'])
        elif k=='lip_press':
            h=d['h2'];lip=d.get('lip',d['H']-d.get('h1',0)-h)
            cyl('Housing',d['D1'],h);cyl('Lip',d['D'],lip,h)
            if d.get('E'):
                # Drain bore is printed; the rear cap's thickness is appearance.
                out[0].values['bore']=d['E']
            ball('Main ball',d['d'],d['H'])
        elif k=='top_flange':
            cyl('Housing',d['D'],d['H']-d['T'])
            cyl('Lip',d['F'],d['T']-d['S'],d['H']-d['T'])
            ball('Main ball',d['d'],d['H'])
        elif k=='plain':
            h=d['h1'] if part.row['type'] in ('C-SSPN','E-BCHAZ','E-BCHPB') else d['H']-d['h1']
            cyl('Housing',d['D'],h);ball('Main ball',d['d'],d['H'])
        elif k=='body_thread':
            end=d['H']-d['h1'];cap=ap['sheet']
            cyl('Housing',d['M'],end-cap,thread=d['M'],socket=d['S'],socket_depth=d['V'],approx_axes=['X'])
            cyl('Nose',d['D'],cap,end-cap,approx_axes=['X'],end_nominal=end)
            ball('Main ball',d['d'],d['H'])
        elif k=='fine_thread':
            cyl('Stud',d['M'],d['L2'],thread=d['M'],pitch=d['pitch'])
            cyl('Lip',d['D'],d['L']-d['L2'],d['L2'])
            holes(out[-1],d['P'],d['a'])
            ball('Main ball',d['d'],d['L']+d['L1'])
        elif k=='stamped':
            t=d.get('t',ap['sheet'])
            cyl('Lower cup',d['D1'],d['h'])
            cyl('Flange',d['D2'],t,d['h'])
            holes(out[-1],d['P'],d['a'],int(d['holes']))
            cyl('Housing',d['D'],d['H']-d['T']-d['h']-t,d['h']+t)
            if 't' not in d:
                out[-1].values['approx_axes']=['X'];out[-2].values['approx_axes']=['X']
            ball('Main ball',d['d'],d['H'])
        elif k in ('unit','air_unit'):
            box('Frame',d['length'],d['width'],d['frame_h'],0,-d['width']/2)
            if k=='unit':xs=d['mount_xs']
            else:xs=[d['mount_x'],d['mount_x']+d['mount_pitch']]
            out[-1].values.update(hole_layout=[[x,sign*d['mount_y'],d['frame_h']] for x in xs for sign in (-1,1)],a=d['a'],cb=d['cb'],Z=d['Z'])
            for i in range(int(d['count'])):
                # Ball roller bodies are appearance where the unit page gives no housing dimensions.
                x=d['first']+i*d['roller_pitch']
                cyl(f'Roller {i+1}',ap['unit_diameter'],d['H']-d['frame_h'],x,0,d['frame_h'],axis='Z',approx=True)
            return out
        else:
            if k in ('flange','square_flange','flange_rear'):
                D=d['D1'];F=d['D'];t=d['t'];h=d['H']-(d['h1'] if k!='flange' else 0)
            elif k=='round_flange':D=d['D'];F=d['D1'];t=d['t'];h=d['H']-d.get('h',d['h1'])
            elif k=='spring_flange':D=d['D1'];F=d['D'];t=d['H1'];h=d['H']
            elif k in ('stamped','oval'):
                D=d['D'];F=d['D2'] if k=='stamped' else d['D1'];t=d.get('t',ap['sheet']);h=d['H']-d['T']
            else:raise ValueError('Unknown ball roller topology '+k)
            cyl('Housing',D,h-t,t)
            if k=='square_flange':out.append(Piece('Flange','clipped_square',dict(D=F,S=d['width'],L=t,base=[0,0,0])))
            else:cyl('Flange',F,t,**({'flats_z':d['width']} if k=='oval' else {}))
            holes(out[-1],d['P'],d['a'],int(d.get('holes',2)),cb=d.get('cb',0),Z=d.get('Z',0))
            if k=='stamped' and 't' not in d:
                out[-1].values['approx_axes']=['X'];out[-2].values['approx_axes']=['X']
            ball('Main ball',d['d'],d.get('H',h)+(d.get('L1',0) if k=='flange' else 0))
        return out
    if family in ('free-roller','sprocket-roller'):
        L=d['length'];D=d['D'];t=d['t'];shaft=d['d'];a=d.get('a',ap['end_clearance']);mode=d.get('mode','B')
        start=a;barrel=L-2*a
        if family=='sprocket-roller':start=d['E'];barrel=L-d['E']-d['C']
        cyl('Tube',D,barrel,start,bore=D-2*t)
        cap=ap['cap_thickness'];capD=D-2*t
        cyl('End cap left',capD,cap,start,approx=True,bore=shaft)
        cyl('End cap right',capD,cap,start+barrel-cap,approx=True,bore=shaft)
        left=d.get('left',d.get('end',0));right=d.get('right',d.get('end',0))
        cyl('Shaft',shaft,L+(left+right if mode!='C' else 0),-left if mode!='C' else 0)
        if parametric or mode=='C' or family=='sprocket-roller' or d.get('ML') or d.get('MR'):
            out[-1].values.update(tap=d['M'],tap_depth=d['tap_depth'],tap_left=True if mode=='C' or family=='sprocket-roller' else d.get('ML',0),tap_right=True if mode=='C' or family=='sprocket-roller' else d.get('MR',0))
        if family=='sprocket-roller':
            for i in range(int(d['sprockets'])):
                cyl(f'Sprocket {i+1}',d['Do'],d['b'],d['T']+i*d['T1'],bore=shaft,approx=False)
            cyl('Sprocket hub',d['Dh'],d['T'],bore=shaft)
        return out
    if family in ('roller-carrier','placon-roller'):
        if family=='placon-roller':
            L=d['length'];W=d['A'];H=d['H'];t=ap['sheet'];n=int(float(d['max_length'] if parametric else L)//float(d['pitch']));pitch=d['pitch'];D=d['D'];RW=d['W'];zh=d['axis_h'];first=pitch/2
            box('Channel base',L,W,t,0,-W/2)
            out[-1].values['approx_axes']=['Z']
            for sign in (-1,1):
                box(f'Channel wall {sign}',L,t,d['frame_h']-t,0,sign*(W/2-t/2)-t/2,t)
                out[-1].values.update(approx_axes=['Y','Z'],top_nominal=d['frame_h'])
        else:
            L=d['length'];pitch=d['pitch'];n=int(d['count']);D=d['D'];RW=d['W'];t=d['t'];first=(L-(d['count']-1)*pitch)/2
            W=d.get('frame_w',d.get('inside',0));zh=d.get('axis_h',d['H']-D/2)
            if k=='wide':
                box('Channel base',L,W,t,0,-W/2)
                for sign in (-1,1):box(f'Channel wall {sign}',L,t,d['rail_height']-t,0,sign*(W/2-t/2)-t/2,t)
            else:
                box('Frame',L,W,t,0,-W/2)
                if k=='cantilever':
                    xs=[d['mount_end'],L-d['mount_end']]
                    if L>=500:xs.insert(1,L/2+(d['middle_offset'] if n%2 else 0))
                    ys=[0]
                else:
                    xs=[d['end'],d['end']+2*d['mount_y'],L-d['end']-2*d['mount_y'],L-d['end']]
                    if L>=500:xs[2:2]=[L/2-d['mount_y'],L/2+d['mount_y']]
                    ys=[0]
                out[-1].values.update(hole_layout=[[x,y,t] for x in xs for y in ys],a=d['a'],hole_positions_approx=k=='zigzag')
        if k=='wide' and d['brackets']:
            for end in (0,1):
                for side in (-1,1):
                    x=end*(L-d['bracket_w']);y=side*W/2-(d['bracket_w'] if side<0 else 0)
                    box(f'Bracket foot {end} {side}',d['bracket_w'],d['bracket_w'],d['bracket_t'],x,y)
                    box(f'Bracket upright {end} {side}',d['bracket_w'],d['bracket_t'],d['bracket_h']-d['bracket_t'],x,side*W/2,d['bracket_t'])
                    out[-2].values['position_approx']=True;out[-1].values['position_approx']=True
        for i in range(n):
            x=first+i*pitch;y=-RW/2
            if k=='cantilever':
                cyl(f'Roller {i+1}',D,RW,x,(d['H']-d['frame_w'])/2,d['H']-RW,axis='Z')
            elif k=='zigzag':
                center=(d['width']-D)/2
                cyl(f'Roller {i+1}',D,RW,x,center if i%2 else -center,d['H']-RW,axis='Z')
            else:cyl(f'Roller {i+1}',D,RW,x,y,zh,axis='Y')
        if family=='placon-roller' and parametric:
            for pc in out:
                if pc.name.startswith('Roller '):
                    pc.values['_when']=['length','ge',f"pitch * {int(pc.name.split()[-1])}"]
        return out
    if family=='placon-bracket':
        # The catalogue specifies shapes and compatible series but no dimensions.
        L=ap['bracket_length'];W=ap['bracket_width'];H=ap['bracket_height'];t=ap['sheet']
        if d['shape'] in ('C','CN','E','EN'):L=2*L
        box('Bracket base',L,W,t,approx=True)
        for side in (0,1):box(f'Bracket wall {side}',L,t,H,0,side*(W-t),t,approx=True)
        if d['shape'] in ('A','B','B-1','B-L','B-R','D-1','HN'):
            x=0 if d['shape']=='A' else L/4 if d['shape']=='B-L' else 3*L/4 if d['shape']=='B-R' else L/2
            box('Support plate',t,W,H,x,0,-H,approx=True)
        if d['shape']=='D-1':box('Top cover',L/2,W,t,L/2,0,H,approx=True)
        if d['shape'] in ('E','EN'):box('Lower support',t,W,H,L/2,0,-H,approx=True)
        if d['shape'] in ('CN','EN'):
            out[0].values['hole_layout']=[[L/3,W/2,t],[2*L/3,W/2,t]]
            out[0].values['a']=t*4
        if d['shape'] in ('B-1','HN'):
            cyl('Pipe saddle',ap['saddle_diameter'],t,L/2,W/2,H,axis='Y',approx=True,bore=ap['saddle_diameter']-2*t)
        return out
    raise ValueError('Unknown family '+family)


def commands(part,parametric=False,prefix=''):
    """Native commands and a geometry plan. Names retain roles for measurement."""
    plan=pieces(part,parametric);out=[]
    def add(command,**params):out.append(dict(command=command,params=params))
    add('component.create',name=part.code if not parametric else 'Part')
    for pc in plan:
        v=pc.values;name=prefix+pc.name+(' '+APPX if pc.approximate or pc.values.get('approx_axes') else '');axis=v.get('axis','X');i='XYZ'.index(axis)
        start_command=len(out)
        if pc.kind=='cylinder':
            add('solid.cylinder',diameter=v['D'],height=v['L'],base=v['base'],axis=axis,operation='new',body_name=name,name=name)
            if v.get('flats'):
                for side in (-1,1):
                    y=v['flats']/2 if side>0 else -v['D']
                    add('solid.box',length=v['L'],width=v['D']-v['flats']/2,height=2*v['D'],corner=[v['base'][0],y,-v['D']],operation='cut',targets=[name],name=prefix+pc.name+f' flat {side}')
            if v.get('flats_z'):
                for side in (-1,1):
                    z=v['flats_z']/2 if side>0 else -v['D']
                    add('solid.box',length=v['L'],width=2*v['D'],height=v['D']-v['flats_z']/2,corner=[v['base'][0],-v['D'],z],operation='cut',targets=[name],name=prefix+pc.name+f' edge {side}')
            if v.get('bore'):add('solid.cylinder',diameter=v['bore'],height=v['L'],base=v['base'],axis=axis,operation='cut',targets=[name],name=prefix+pc.name+' bore')
        elif pc.kind=='box':add('solid.box',length=v['L'],width=v['W'],height=v['H'],corner=v['base'],operation='new',body_name=name,name=name)
        elif pc.kind=='hex':
            R=v['S']/math.sqrt(3)
            pts=[[R*math.cos(math.pi/6+j*math.pi/3),R*math.sin(math.pi/6+j*math.pi/3)] for j in range(6)]
            add('sketch.create',plane={'origin':v['base'],'x_dir':[0,1,0],'y_dir':[0,0,1]},name=prefix+pc.name+' profile');add('sketch.line',points=pts,closed=True);add('sketch.finish')
            add('solid.extrude',distance=v['L'],body_name=name,name=name)
        elif pc.kind=='clipped_square':
            r=v['D']/2;q=v['S']/math.sqrt(2);delta=root(2*r*r-q*q)
            a=(q+delta)/2;b=(q-delta)/2
            pts=[[a,b],[b,a],[-b,a],[-a,b],[-a,-b],[-b,-a],[b,-a],[a,-b]]
            mids=[[0,r],[-r,0],[0,-r],[r,0]]
            add('sketch.create',plane='YZ',name=prefix+pc.name+' profile')
            for j in range(4):
                add('sketch.line',points=[pts[2*j],pts[2*j+1]])
                add('sketch.arc.three_point',start=pts[2*j+1],through=mids[j],end=pts[(2*j+2)%8])
            add('sketch.finish');add('solid.extrude',distance=v['L'],body_name=name,name=name)
        elif pc.kind=='ball':
            cx=v['top']-v['D']/2;rr=v['D']/2
            add('sketch.create',plane={'origin':[0,v['y'],v['z']],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=prefix+pc.name+' profile')
            add('sketch.arc.three_point',start=[cx-rr,0],through=[cx,rr],end=[cx+rr,0])
            add('sketch.line',points=[[cx+rr,0],[cx-rr,0]])
            add('sketch.finish');add('solid.revolve',axis='x',body_name=name,name=name)
        if v.get('slot_width'):
            add('solid.box',length=v['slot_depth'],width=v['slot_width'],height=2*v['D'],corner=[v['base'][0],-v['slot_width']/2,-v['D']],operation='cut',targets=[name],name=prefix+pc.name+' screwdriver slot')
        if v.get('socket'):
            rr=v['socket']/math.sqrt(3)
            pts=[[rr*math.cos(math.pi/6+j*math.pi/3),rr*math.sin(math.pi/6+j*math.pi/3)] for j in range(6)]
            add('sketch.create',plane={'origin':v['base'],'x_dir':[0,1,0],'y_dir':[0,0,1]},name=prefix+pc.name+' socket profile')
            add('sketch.line',points=pts,closed=True);add('sketch.finish')
            add('solid.extrude',distance=v['socket_depth'],operation='cut',targets=[name],name=prefix+pc.name+' socket')
        if v.get('thread'):
            face=list(v['base']);face[i]+=v['L']/2;face[(i+1)%3]+=v['D']/2
            # Face selectors are literal, even in a model with parameter-driven dimensions.
            designation=f"M{float(v['thread']):g}"+(f"x{float(v['pitch']):g}" if v.get('pitch') else '')
            add('solid.thread',face=concrete(face),designation=designation,extent='length',length=v['L'],name=prefix+pc.name+' thread')
        if v.get('P'):
            # Hole circle lies in YZ for axial ball roller mounting.
            h=v['L'];n=int(v['n'])
            for j in range(n):
                theta=2*math.pi*j/n;pos=[v['base'][0]+h,v['P']/2*math.cos(theta),v['P']/2*math.sin(theta)]
                kw=dict(type='counterbore',cb_diameter=v['cb'],cb_depth=v['Z']) if v.get('cb') else {}
                add('solid.hole',position=pos,direction=[-1,0,0],diameter=v['a'],targets=[name],name=prefix+pc.name+f' hole {j+1}',**kw)
        if v.get('hole_layout'):
            for index,position in enumerate(v['hole_layout']):
                kw=dict(type='counterbore',cb_diameter=v['cb'],cb_depth=v['Z']) if v.get('cb') else {}
                add('solid.hole',position=position,direction=[0,0,-1],diameter=v['a'],targets=[name],name=prefix+pc.name+f' mounting {index+1}'+(' '+APPX if v.get('hole_positions_approx') else ''),**kw)
        if v.get('tap'):
            for side in ('left','right'):
                flag=v['tap_'+side]
                if not flag and not isinstance(flag,Scalar):continue
                x=v['base'][0]+(v['L'] if side=='right' else 0)
                add('solid.hole',position=[x,0,0],direction=[-1 if side=='right' else 1,0,0],thread=f"M{float(v['tap']):g}",depth=v['tap_depth'],targets=[name],name=prefix+pc.name+' tap '+side)
                if isinstance(flag,Scalar):out[-1]['_when']=[flag.expr,'ge','1']
        if v.get('_when'):
            for command in out[start_command:]:command['_when']=v['_when']
        if parametric:
            for command in out[start_command:]:command['_role']=pc.name
    component=part.code if not parametric else 'Part'
    add('component.metadata.set',component=component,part_number=part.code,description=part.description,material=part.material)
    add('document.metadata.set',values=dict(part_number=part.code,description=part.description))
    return (symbolic(out) if parametric else concrete(out)),plan


def bounds(pc):
    v=pc.values
    if pc.kind=='box':return list(v['base']),[a+b for a,b in zip(v['base'],[v['L'],v['W'],v['H']])]
    if pc.kind=='cylinder':
        i='XYZ'.index(v['axis']);lo=[x-v['D']/2 for x in v['base']];hi=[x+v['D']/2 for x in v['base']];lo[i]=v['base'][i];hi[i]=lo[i]+v['L']
        if v.get('flats'):lo[1]=-v['flats']/2;hi[1]=v['flats']/2
        if v.get('flats_z'):lo[2]=-v['flats_z']/2;hi[2]=v['flats_z']/2
        return lo,hi
    if pc.kind=='clipped_square':return [0,-v['D']/2,-v['D']/2],[v['L'],v['D']/2,v['D']/2]
    if pc.kind=='hex':
        r=v['S']/math.sqrt(3);return [v['base'][0],-v['S']/2,-r],[v['base'][0]+v['L'],v['S']/2,r]
    raise ValueError(pc.kind)


def check(part,sc,out):
    first=run_measure(sc,[dict(command='inspect.measure',params={})],out,slug(part.code)+'.bodies')[0]
    bodies=first['bodies'];R=Rows();plan=pieces(part);R.eq('closed body count',len(plan),sum(bool(b['closed']) for b in bodies),part.source)
    for pc in plan:
        suffix=pc.name+(' '+APPX if pc.approximate or pc.values.get('approx_axes') else '')
        found=[b for b in bodies if b['name'].endswith(suffix)]
        R.eq('body '+pc.name,1,len(found),part.source)
        if pc.approximate or not found:continue
        b=found[0];lo,hi=bounds(pc)
        for i,axis in enumerate('XYZ'):
            if axis in pc.values.get('approx_axes',[]):continue
            R.num(pc.name+' '+axis+' size',hi[i]-lo[i],b['bbox']['max'][i]-b['bbox']['min'][i],.01,part.source)
            if not pc.values.get('position_approx'):R.num(pc.name+' '+axis+' origin',lo[i],b['bbox']['min'][i],.01,part.source)
        v=pc.values
        if v.get('end_nominal'):R.num(pc.name+' front plane',v['end_nominal'],b['bbox']['max'][0],.01,part.source)
        if v.get('top_nominal'):R.num(pc.name+' top plane',v['top_nominal'],b['bbox']['max'][2],.01,part.source)
        if pc.kind in ('cylinder','clipped_square') or v.get('P') or v.get('hole_layout') or v.get('socket'):
            replies=run_measure(sc,[dict(command='model.faces',params={'body':b['name']})],out,slug(part.code)+'.'+slug(pc.name))
            faces=replies[0]['faces'];g=cyl_groups(faces)
            if pc.kind=='clipped_square':
                projections=[abs(f['centroid'][1]+f['centroid'][2])*math.sqrt(2) for f in faces if f.get('plane_normal') and abs(f['plane_normal'][1])>.7 and abs(f['plane_normal'][2])>.7]
                R.true(pc.name+' across flats',any(abs(w-v['S'])<.01 for w in projections),part.source)
            if v.get('bore'):R.true(pc.name+' bore',round(v['bore']/2,3) in g,part.source)
            if v.get('slot_width'):
                planes=[f for f in faces if f.get('plane_normal')]
                for side in (-1,1):
                    R.true(pc.name+' slot side '+str(side),any(abs(f['centroid'][1]-side*v['slot_width']/2)<.01 and abs(f['plane_normal'][1])>.99 for f in planes),part.source)
                R.true(pc.name+' slot depth',any(abs(f['centroid'][0]-v['base'][0]-v['slot_depth'])<.01 and abs(f['plane_normal'][0])>.99 for f in planes),part.source)
            if v.get('socket'):
                walls=[f for f in faces if f.get('plane_normal') and abs(f['plane_normal'][0])<.01]
                offsets=[abs(f['centroid'][1]*f['plane_normal'][1]+f['centroid'][2]*f['plane_normal'][2]) for f in walls]
                R.true(pc.name+' hex socket across flats',any(abs(2*x-v['socket'])<.01 for x in offsets),part.source)
                R.true(pc.name+' hex socket floor',any(f.get('plane_normal') and abs(f['plane_normal'][0])>.99 and abs(f['centroid'][0]-v['base'][0]-v['socket_depth'])<.01 for f in faces),part.source)
            if v.get('cb'):
                axis=2 if v.get('hole_layout') else 0
                top=(v['base'][2]+v['H']) if axis==2 else v['base'][0]+v['L']
                floors=[f for f in faces if f.get('plane_normal') and abs(f['plane_normal'][axis])>.99 and abs(f['centroid'][axis]-(top-v['Z']))<.01]
                R.eq(pc.name+' counterbore floors',len(v['hole_layout']) if axis==2 else int(v['n']),len(floors),part.source)
            if v.get('hole_layout'):
                axes={(round(o[0],3),round(o[1],3)) for o,a in g.get(round(v['a']/2,3),[]) if abs(a[2])>.99}
                expected={(round(p[0],3),round(p[1],3)) for p in v['hole_layout']}
                if v.get('hole_positions_approx'):R.eq(pc.name+' mounting hole count',len(expected),len(axes),part.source)
                else:R.eq(pc.name+' mounting layout',expected,axes,part.source)
                if v.get('cb'):R.true(pc.name+' counterbore diameter',round(v['cb']/2,3) in g,part.source)
            if v.get('P'):
                axes={(round(o[1],3),round(o[2],3)) for o,a in g.get(round(v['a']/2,3),[]) if abs(a[0])>.99}
                expected={(round(v['P']/2*math.cos(2*math.pi*j/int(v['n'])),3),round(v['P']/2*math.sin(2*math.pi*j/int(v['n'])),3)) for j in range(int(v['n']))}
                R.eq(pc.name+' hole positions',expected,axes,part.source)
                if v.get('cb'):R.true(pc.name+' counterbore diameter',round(v['cb']/2,3) in g,part.source)
    meta=run_measure(sc,[dict(command='document.metadata',params={}),dict(command='model.threads',params={}),dict(command='component.metadata',params={'component':part.code})],out,slug(part.code)+'.meta')
    R.eq('part number',part.code,find_key(meta[0],'part_number'),part.source)
    R.eq('catalogue material and alterations',part.material,find_key(meta[2],'material'),part.source)
    expected=[]
    for p in plan:
        v=p.values
        if v.get('thread'):expected.append(f"M{v['thread']:g}"+(f"x{v['pitch']:g}" if v.get('pitch') else ''))
        if v.get('tap'):
            expected += [f"M{v['tap']:g}"]*sum(bool(v['tap_'+s]) for s in ('left','right'))
    R.eq('thread designations',sorted(expected),sorted(t['designation'] for t in meta[1]['threads']),part.source)
    return R
