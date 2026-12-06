"""Catalogue-driven gripper envelopes, interfaces and total-travel endpoints.

Frame: centred X/Y end view, tool datum Z=0, cable end Z=H.
Only the named appearance outlines use dimensions absent from the catalogue.
"""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
DATA = Path(__file__).resolve().parent.parent / 'data'
MODELS = [{k: num(v) for k,v in r.items()} for r in read_csv(DATA/'models.csv')]
HOLES = [{k: num(v) for k,v in r.items()} for r in read_csv(DATA/'holes.csv')]
MESSAGE = 'Unsupported catalogue combination; select a listed model, its printed protocol, and L1, L3 or L5'
POSE_MESSAGE = 'Unsupported pose; use the drawn pose or the open total-travel endpoint'
APPX = '(appearance, approximate)'
# These are outline choices, never catalogue dimensions or spec-check targets.
JAW_DEPTH = 10.0
EDGE_ALLOWANCE = 2.0
@dataclass
class Gripper:
    code: str
    d: dict
    opened: bool = False
    @property
    def description(self):
        return 'MISUMI Economy electric gripper '+self.code+'; '+('open total-travel endpoint' if self.opened else 'drawn pose')+'; housing and jaw outline '+APPX+'; no accessory fingers or cups'
    @property
    def holes(self): return [h for h in HOLES if h['key']==self.d['key']]
    @property
    def travel(self): return self.d['stroke'] if self.opened else 0
    @property
    def rotary(self): return 'ELGPRS' in self.d['stem']
    @property
    def moving(self): return bool(self.d['stroke'])
    def body(self, owner): return {'housing': 'Housing', 'left': 'Left jaw', 'right': 'Right jaw', 'carrier': 'Rotary carrier'}[owner]
    def point(self,h):
        x=h['x']
        if h['owner']=='left': x-=self.travel/2
        if h['owner']=='right': x+=self.travel/2
        return [x,h['y'],h['z']]

def parse(code, opened=False):
    if not isinstance(opened,bool):raise CodeError(POSE_MESSAGE)
    parts=code.strip().upper().split()
    if len(parts)>1:
        if len(parts)!=2 or parts[1]!='OPEN':raise CodeError(POSE_MESSAGE)
        opened=True
    code=parts[0] if parts else ''
    for d in MODELS:
        if code in [d['stem']+'-'+d['protocol']+'-L'+str(c) for c in (1,3,5)]:
            if opened and not d['stroke']:raise CodeError('Vacuum grippers have no jaw stroke')
            return Gripper(code,d,opened)
    raise CodeError(MESSAGE)
class CodeError(ValueError): pass

def commands(s):
    d=s.d;c=[]
    def add(command,**params):c.append(dict(command=command,params=params))
    def box(name,x0,x1,y0,y1,z0,z1):
        sk=name+' outline'
        add('sketch.create',plane=dict(origin=[0,0,z0],x_dir=[1,0,0],y_dir=[0,1,0]),name=sk)
        add('sketch.line',points=[[x0,y0],[x1,y0],[x1,y1],[x0,y1]],closed=True)
        add('sketch.finish')
        add('solid.extrude',distance=z1-z0,operation='new',body_name=name,name=name+' '+APPX)
        add('browser.visibility',items=[sk],visible=False)
    add('component.create',name=s.code)
    front=d['body_front'] if s.rotary else (JAW_DEPTH if s.moving else 0)
    box(s.body('housing'),-d['L']/2,d['L']/2,-d['W']/2,d['W']/2,front,d['H'])
    if s.rotary:
        diameter=d['carrier_diameter'] or d['W']*0.8
        add('solid.cylinder',diameter=diameter,height=d['carrier_top']-JAW_DEPTH,base=[d['tool_offset_x'],0,JAW_DEPTH],axis='Z',operation='new',body_name=s.body('carrier'),name='Rotary carrier '+APPX)
    if s.moving:
        for owner,sgn in [('left',-1),('right',1)]:
            hh=[h for h in s.holes if h['owner']==owner]
            xx=[h['x'] for h in hh]
            yy=[h['y'] for h in hh]
            shift=sgn*s.travel/2
            box(s.body(owner),min(xx)-EDGE_ALLOWANCE+shift,max(xx)+EDGE_ALLOWANCE+shift,min(yy)-EDGE_ALLOWANCE-2,max(yy)+EDGE_ALLOWANCE+2,0,JAW_DEPTH)
    for i,h in enumerate(s.holes):
        axis=h['axis']; xyz=s.point(h)
        direction=[0,0,0]
        ix='XYZ'.index(axis)
        direction[ix]=h['inward']
        kw={'thread':h['thread']} if h['thread'] else {'diameter':h['diameter']}
        if h['counterbore']:
            kw.update(type='counterbore',cb_diameter=h['counterbore'],cb_depth=h['counterbore_depth'])
        add('solid.hole',position=xyz,direction=direction,depth=h['depth'],targets=[s.body(h['owner'])],name=h['label'],**kw)
    add('component.metadata.set',component=s.code,part_number=s.code,description=s.description,material='Aluminum alloy; anodized')
    add('document.metadata.set',values=dict(part_number=s.code,description=s.description))
    return c

def parse_build(code, open=False, **options):
    if options:raise CodeError(POSE_MESSAGE)
    s=parse(code,open);return s,commands(s)
