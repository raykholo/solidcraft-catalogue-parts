"""Catalogue motor brackets: X across the front, Y through thickness, base at Z=0.

The motor pilot runs along Y at X=0, Z=h. All dimensions are read from CSV.
Undimensioned edge breaks are omitted, with no vendor artwork or CAD used.
"""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
DATA=Path(__file__).resolve().parents[1]/'data'
ROWS={r['code']:{k:num(v) for k,v in r.items()} for r in read_csv(DATA/'brackets.csv')}
INVALID='Unsupported bracket code or shaft height; choose a listed catalogue bracket'
BUNDLE='Support-unit bundles -S and -SET are unsupported: the catalogue does not specify the included support models'
class CodeError(ValueError): pass
@dataclass
class Bracket:
    code: str
    d: dict
    @property
    def description(self):
        return ('MISUMI Economy motor bracket '+self.code+'. A6061, clear anodized. '
                'Pilot bore D H8; nominal dimensions, tolerances echoed only. '
                'Shaft height h tolerance -'+str(self.d['h_tol_minus'])+'/+'+str(self.d['h_tol_plus'])+' mm. '
                'Edge breaks and corner chamfers (appearance, approximate) omitted. Bracket only; no support units.')
def parse(code):
    code=code.strip().upper()
    if code.endswith(('-S','-SET')): raise CodeError(BUNDLE)
    if code not in ROWS: raise CodeError(INVALID)
    return Bracket(code,ROWS[code])
def geometry(d,body,threads=None,all_features=False):
    c=[]
    def add(command,**params):c.append({'command':command,'params':params})
    def e(k,tail=''):return str(d[k])+tail
    add('component.create',name='Bracket')
    add('sketch.create',plane={'origin':[0,e('T',' / 2'),0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name='Bracket profile')
    add('sketch.line',points=[[e('F',' / -2'),0],[e('F',' / 2'),0],[e('F',' / 2'),d['H2']],[e('W',' / 2'),d['H2']],[e('W',' / 2'),d['H1']],[e('W',' / -2'),d['H1']],[e('W',' / -2'),d['H2']],[e('F',' / -2'),d['H2']]],closed=True)
    add('sketch.finish')
    add('solid.extrude',distance=d['T'],name='Bracket body',body_name=body)
    add('solid.cylinder',diameter=d['D'],height=e('T',' + 2'),base=[0,e('T',' / -2 - 1'),d['h']],axis='Y',operation='cut',targets=[body],name='Motor pilot bore')
    for sign in [-1,1]:
        add('solid.cylinder',diameter=d['d1'],height=e('H2',' + 2'),base=[e('P',f' * {sign} / 2'),0,-1],axis='Z',operation='cut',targets=[body],name=f'Base fixing {sign}')
    points=[]
    for sx in [-1,1]:
        for sz in [-1,1]:
            x=e('PCD',f' * {sx} / sqrt(8)') if d['_pcd'] else e('C',f' * {sx} / 2')
            dz=e('PCD',f' * {sz} / sqrt(8)') if d['_pcd'] else e('C',f' * {sz} / 2')
            points.append([x,e('h',' + '+dz)])
    if (not d['M'] or all_features) and d.get('_clearance',True):
        for i,(x,z) in enumerate(points,1):
            name=f'Motor through hole {i}'
            add('solid.cylinder',diameter=d['V'],height=e('T',' + 2'),base=[x,e('T',' / -2 - 1'),z],axis='Y',operation='cut',targets=[body],name=name)
            if all_features:add('timeline.suppress',feature=name,suppressed=True)
    thread_types=threads if threads is not None else ([d['M']] if d['M'] else [])
    if thread_types:
        add('sketch.create',plane={'origin':[0,e('T',' / -2'),0],'x_dir':[1,0,0],'y_dir':[0,0,1]},name='Motor thread centres')
        for x,z in points:add('sketch.point',point=[x,z])
        add('sketch.finish')
        for thread in thread_types:
            add('solid.hole',sketch='Motor thread centres',thread=thread,depth=d['T'],targets=[body],name='Motor thread '+thread)
            if all_features:add('timeline.suppress',feature='Motor thread '+thread,suppressed=True)
        add('browser.visibility',items=['Motor thread centres'],visible=False)
    add('browser.visibility',items=['Bracket profile'],visible=False)
    return c
def commands(s):
    d=dict(s.d,_pcd=bool(s.d['PCD']))
    c=geometry(d,s.code)
    c[0]["params"]["name"]=s.code
    c += [{'command':'component.metadata.set','params':{'component':s.code,'part_number':s.code,'description':s.description,'material':'A6061; clear anodized'}},
          {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]
    return c
def parse_build(code):
    s=parse(code);return s,commands(s)
