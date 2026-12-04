"""Catalogue-driven motor geometry. Shaft axis Z; mounting face Z=0, body behind it."""
from dataclasses import dataclass
from pathlib import Path
from runtime.table import read_csv, num
class CodeError(ValueError): pass
ROWS = {r['code']: {k: num(v) for k,v in r.items()} for r in read_csv(Path(__file__).resolve().parents[1] / 'data/motors.csv')}
APP = {k: num(v) for k,v in read_csv(Path(__file__).resolve().parents[1] / 'data/appearance.csv')[0].items() if k in ['depth','width','flat_length']}
for r in ROWS.values(): r.update(APP)
MESSAGE = 'Unsupported motor code or option; choose an exact catalogue code from codes.txt'
@dataclass
class Motor:
    code: str
    d: dict
    @property
    def description(self): return 'MISUMI Economy motor ' + self.code + '. Internals, connectors, cables and edge details (appearance, approximate) omitted. Housing outlines, gearbox thread depth and flat length (appearance, approximate).'
def parse(code):
    code=code.strip().upper()
    if code not in ROWS: raise CodeError(MESSAGE)
    return Motor(code, ROWS[code])
def geometry(d, body):
    c=[]
    def add(cmd, **p): c.append({'command':cmd,'params':p})
    # Numeric Python values and symbolic parameter expressions use the same topology.
    def expr(k, suffix=''): return str(d[k])+suffix
    add('component.create',name='Motor')
    add('solid.box',length=d['width'],width=d['width'],height=d['length'],corner=[expr('width',' / -2'),expr('width',' / -2'),expr('length',' * -1')],name='Motor body',body_name=body)
    if d.get('_servo'):
        # Rear housing outline is appearance; the flange has the published LC and LG.
        c[-1]['params'].update(length=expr('width',' * 0.8'),width=expr('width',' * 0.8'),corner=[expr('width',' * -0.4'),expr('width',' * -0.4'),expr('length',' * -1')])
        add('solid.box',length=d['width'],width=d['width'],height=d['flange'],corner=[expr('width',' / -2'),expr('width',' / -2'),expr('flange',' * -1')],operation='join',targets=[body],name='Mounting flange')
    # Gear housing is present only in the geared family.
    if 'gear_width' in d and d.get('_geared'):
        add('solid.box',length=d['gear_width'],width=d['gear_width'],height=d['gear_length'],corner=[expr('gear_width',' / -2'),expr('gear_width',' / -2'),0],operation='join',targets=[body],name='Gear housing')
    front=expr('gear_length') if d.get('_geared') else '0'
    add('solid.cylinder',diameter=d['pilot'],height=d['pilot_length'],base=[0,0,front],axis='Z',operation='join',targets=[body],name='Pilot')
    add('solid.cylinder',diameter=d['shaft'],height=d['extension'],base=[0,0,front],axis='Z',operation='join',targets=[body],name='Shaft')
    if d.get('_flat'):
        add('solid.box',length=expr('shaft',' * 2'),width=d['shaft'],height=d['flat_length'],corner=[expr('shaft',' * -1'),expr('flat',' - '+str(d['shaft'])+' / 2'),front+' + '+expr('extension')+' - '+expr('flat_length')],operation='cut',targets=[body],name='Shaft flat')
    if d.get('_key'):
        # Published KH is shaft-bottom to keyway floor. Key itself is not supplied geometry.
        add('solid.box',length=d['key_width'],width=d['shaft'],height=d['key_length'],corner=[expr('key_width',' / -2'),expr('key_height',' - '+str(d['shaft'])+' / 2'),front+' + '+expr('key_offset')],operation='cut',targets=[body],name='Keyway')
    for sx in [-1,1]:
        for sy in [-1,1]:
            x=expr('spacing',f' * {sx} / 2') if not d.get('_pcd') else expr('pcd',f' * {sx} / sqrt(8)')
            y=expr('spacing',f' * {sy} / 2') if not d.get('_pcd') else expr('pcd',f' * {sy} / sqrt(8)')
            name=f'Mount {sx} {sy}'
            if d.get('_thread'):
                add('sketch.create',plane={'origin':[0,0,front],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=name)
                add('sketch.point',point=[x,y]);add('sketch.finish')
                add('solid.hole',sketch=name,thread=d['_thread'],depth=d['depth'],targets=[body],name=name+' thread')
                add('browser.visibility',items=[name],visible=False)
                if d.get('_both_holes'):add('timeline.suppress',feature=name+' thread',suppressed=True)
            if not d.get('_thread') or d.get('_both_holes'):
                add('solid.cylinder',diameter=d['hole'],height=expr('length',' + 2'),base=[x,y,expr('length',' * -1 - 1')],axis='Z',operation='cut',targets=[body],name=name+' bore')
                if d.get('_both_holes'):add('timeline.suppress',feature=name+' bore',suppressed=True)
    if d.get('_tip_thread'):
        tip_threads=['M3','M5'] if d.get('_all_tips') else [d['_tip_thread']]
        for thread in tip_threads:
            nm='Shaft end '+thread
            add('sketch.create',plane={'origin':[0,0,front+' + '+expr('extension')],'x_dir':[1,0,0],'y_dir':[0,1,0]},name=nm)
            add('sketch.point',point=[0,0]);add('sketch.finish')
            add('solid.hole',sketch=nm,thread=thread,depth=d['tip_depth'],targets=[body],name=nm+' tap')
            add('browser.visibility',items=[nm],visible=False)
            if d.get('_all_tips'):add('timeline.suppress',feature=nm+' tap',suppressed=True)
    return c
def flags(d):
    return dict(d,_geared=bool(d['gear_width']),_flat=bool(d['flat']),_key=bool(d['key_width']),_pcd=bool(d['pcd']),_thread=d['thread'],_servo=bool(d['flange']),_tip_thread=d['tip_thread'])
def commands(s):
    c=geometry(flags(s.d),s.code)
    c += [{'command':'component.metadata.set','params':{'component':'Motor','part_number':s.code,'description':s.description,'material':'Unspecified'}}, {'command':'document.metadata.set','params':{'values':{'part_number':s.code,'description':s.description}}}]
    return c
def parse_build(code):
    s=parse(code);return s,commands(s)
