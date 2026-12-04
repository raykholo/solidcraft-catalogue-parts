"""Build a single expression-driven conveyor model and catalogue configurations."""
import sys,csv,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]));sys.path.insert(0,str(HERE.parent/'src'))
import conveyor as c
from runtime.parametric import kit as pk
PKG=HERE/'conveyor'
def write():
    for name in ('geometry','options','alterations'):
        rows=list(csv.DictReader((HERE.parent/'data'/f'{name}.csv').open()))
        pk.write_csv(PKG/'tables'/f'{name}.csv',['key']+list(rows[0]),[[str(i)]+list(r.values()) for i,r in enumerate(rows)])
    lines=['format = "solidcraft-generator/2"','id = "timing-belt-dual-built-in-50-conveyor"','name = "MISUMI timing belt conveyor"','license = "CC0-1.0"','model = "conveyor.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }','length = { type = "int", min = '+c.O['L_min']+', max = '+c.O['L_max']+', unit = "mm" }','spacing = { type = "int", min = 10, max = 600, unit = "mm" }',"[[template]]","pattern = '{raw}'"]
    for i,g in enumerate(c.G):
        lines += ['[rows."'+str(i)+'"]','source = "S1"','page = "'+g['page']+'"','status = "verified"']
    for name in ('drive_x', 'side', 'motor_on', 'belt_on', 'bracket_on'):
        lines.insert(lines.index('[[template]]'), name+' = { type = "'+('decimal' if name=='drive_x' else 'int')+'", min = -1, max = 3000'+(', unit = "mm"' if name=='drive_x' else '')+' }')
    (PKG/'generator.toml').write_text('\n'.join(lines)+'\n')
def build():
    s=c.parse((HERE.parent/'codes.txt').read_text().splitlines()[0]); rows=[]
    for i,g in enumerate(c.G):
        v=dict(length=s.L,spacing=g['B'] if c.O['single']=='1' else s.B,fw=g['width'],fh=g['height'],pd=g['pulley'],end=g['end'],drive_x=s.L/2 if 'center' in HERE.parent.name else g['end']*2,side=1,motor_on=1,belt_on=1,bracket_on=0)
        rows.append((str(i),{'param:'+k:('length / 2' if k=='drive_x' and 'center' in HERE.parent.name else str(x)+('' if k in ('side','motor_on','belt_on','bracket_on') else ' mm')) for k,x in v.items()}))
    cmds=c.commands(s,True);cmds.insert(0,{'command':'parameters.add','params':{'name':'ordering','expression':'\"'+s.code+'\"','unit':'text'}})
    features = [x['params']['feature'] for x in cmds if x['command']=='timeline.suppress']
    def rules(ids):
        out=[]
        for i,name in enumerate(features):
            flag='belt_on' if name.startswith('Belt') else 'bracket_on' if name.startswith('Controller') else 'motor_on'
            for value in (0,1):
                out.append({'id':f'optional-{i}-{value}','name':name,'condition':{'type':'parameter','parameter':flag,'operator':'eq','expression':str(value)},'effect':{'type':'drive_suppression','feature':ids[name],'value':value==0}})
        return out
    pk.build_model(PKG,'conveyor.sc',cmds,['length','spacing','fw','fh','pd','end','drive_x','side','motor_on','belt_on','bracket_on'],features,rows,rules,'0')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--package-only',action='store_true');args=a.parse_args();write()
    if not args.package_only: build()
