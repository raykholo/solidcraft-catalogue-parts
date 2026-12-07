"""Build one reusable native model, controlled by catalogue resolver parameters."""
from pathlib import Path
import argparse
import importlib
import shutil
import sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from runtime.table import read_csv
from runtime.parametric import cli
from runtime.parametric.kit import build_model
sh=importlib.import_module('vendors.misumi.shaft.rotary-shaft.src.shaft')
PKG=HERE/'rotary-shaft'
MODEL=read_csv(HERE.parent/'data/model.csv')

def commands():
    cmds=[];columns=[];features=[];conditions={}
    def add(command,**params):cmds.append({'command':command,'params':params})
    def param(name,value,unit='mm'):
        columns.append(name);add('parameters.add',name=name,expression=str(value),unit=unit)
    def unit(name,condition,body):
        body(name);features.append(name);conditions[name]=condition
        add('timeline.suppress',feature=name,suppressed=True)
    add('component.create',name='Rotary shaft')
    param('raw',"'E-SFHR6-100'",'text')
    for row in MODEL:
        tag=row['key']
        for i in range(int(row['count'])):
            p=f'{tag}{i}_'
            param(p+'on',1 if tag=='segments' and i==0 else 0,'')
            for col in row['columns'].split('|'):
                value={'x':0,'n':100 if tag=='segments' else 1,'d':50,'outer':50,'b':2,'t':1.2,'m':3,'depth':6,'c':2}[col]
                param(p+col,value)
            if tag=='slots':param(p+'co',1,'');param(p+'si',0,'')
            if tag=='taps':param(p+'dir',1,'')
    def on(p):return {'type':'parameter','parameter':p+'on','operator':'eq','expression':'1'}
    # The first cylinder is permanent; every valid code contains at least one section.
    add('solid.cylinder',diameter='segments0_d',height='segments0_n',base=['segments0_x',0,0],axis='X',operation='new',body_name='Shaft',name='Section 0')
    for i in range(1,5):
        p=f'segments{i}_';name=f'Section {i}'
        unit(name,on(p),lambda name,p=p:add('solid.cylinder',diameter=p+'d',height=p+'n',base=[p+'x',0,0],axis='X',operation='join',targets=['Shaft'],name=name))
    for i in range(8):
        p=f'grooves{i}_';name=f'Groove {i}'
        add('sketch.create',plane='XY',name=name+' sketch')
        add('sketch.line',points=[[p+'x',p+'d / 2'],[p+'x + '+p+'n',p+'d / 2'],[p+'x + '+p+'n',p+'outer'],[p+'x',p+'outer']],closed=True)
        add('sketch.finish')
        unit(name,on(p),lambda name:add('solid.revolve',axis='x',operation='cut',targets=['Shaft'],name=name))
    for i in range(16):
        p=f'slots{i}_'
        # Plane directions take numbers only, so the slot is drawn on one plane with its corners
        # rotated by the unitless direction coefficients co and si (the Python model's plane axes).
        name=f'Slot {i}'
        add('sketch.create',plane={'origin':[p+'x',0,0],'x_dir':[0,1,0],'y_dir':[0,0,1]},name=name+' sketch')
        z=p+'d / 2 - '+p+'t'
        def turn(u,v,p=p):return [f'({u}) * {p}co - ({v}) * {p}si',f'({u}) * {p}si + ({v}) * {p}co']
        add('sketch.line',points=[turn('-'+p+'b / 2',z),turn(p+'b / 2',z),turn(p+'b / 2',p+'d'),turn('-'+p+'b / 2',p+'d')],closed=True)
        add('sketch.finish')
        unit(name,on(p),lambda name,p=p:add('solid.extrude',distance=p+'n',operation='cut',targets=['Shaft'],name=name))
    sizes=sorted({float(m) for r in sh.FAMILIES.values() for m in r['tap_choices'].split('|') if m and m!='2.6'})
    for i in range(2):
        p=f'taps{i}_'
        # A hole keeps the direction it was built with, so each end has its own: dir 1 drills +X from
        # the near end, -1 drills -X from the far end (a far-end tap may be the only one).
        for m in sizes:
            for d in (1,-1):
                name=f'Tap {i} M{m:g}'+('' if d==1 else ' far end')
                cond={'type':'all','conditions':[on(p),{'type':'parameter','parameter':p+'m','operator':'eq','expression':f'{m:g} mm'},
                    {'type':'parameter','parameter':p+'dir','operator':'eq','expression':str(d)}]}
                unit(name,cond,lambda name,p=p,m=m,d=d:add('solid.hole',position=[p+'x',0,0],direction=[d,0,0],thread=f'M{m:g}',depth=p+'depth',targets=['Shaft'],name=name))
    for i in range(2):
        p=f'chamfers{i}_';name=f'Chamfer {i}'
        add('sketch.create',plane='XY',name=name+' sketch')
        add('sketch.line',points=[[p+'x - '+p+'c',p+'d / 2 - abs('+p+'c)'],[p+'x',p+'d / 2 - abs('+p+'c)'],[p+'x + '+p+'c',p+'d / 2'],[p+'x + '+p+'c',p+'d / 2 + abs('+p+'c)'],[p+'x - '+p+'c',p+'d / 2 + abs('+p+'c)']],closed=True)
        add('sketch.finish')
        unit(name,on(p),lambda name:add('solid.revolve',axis='x',operation='cut',targets=['Shaft'],name=name))
    return cmds,columns,features,conditions

def build(out=None):
    if out is None:
        ap=argparse.ArgumentParser();ap.add_argument('--out',default=str(HERE));out=ap.parse_args().out
    pkg=Path(out)/PKG.name;pkg.mkdir(parents=True,exist_ok=True)
    if pkg.resolve()!=PKG.resolve():
        for name in ('generator.toml','generator.rhai'):shutil.copyfile(PKG/name,pkg/name)
    (pkg/'tables').mkdir(exist_ok=True)
    for path in (HERE.parent/'data').glob('*.csv'):shutil.copyfile(path,pkg/'tables'/path.name)
    cmds,columns,features,conditions=commands()
    def rules(ids):
        r=[]
        for name,cond in conditions.items():
            for enable in (True,False):
                r.append({'id':name+str(enable),'name':name+(' on' if enable else ' off'),'condition':cond if enable else {'type':'not','condition':cond},'effect':{'type':'drive_suppression','feature':ids[name],'value':not enable}})
        return r
    build_model(pkg,'rotary-shaft.sc',cmds,columns,features,[('base',{})],rules,'base')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',default=str(HERE));a=ap.parse_args();build(Path(a.out))
