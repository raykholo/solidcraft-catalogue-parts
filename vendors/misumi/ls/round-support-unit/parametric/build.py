"""Build one parameter-driven support body, configured by catalogue rows."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
sys.path.insert(0,str(HERE.parent/'src'))
import support
from runtime.parametric import kit as pk
NAME=HERE.parent.name
PKG=HERE/NAME

ANGLES={'tap_angle','plate_angle'}   # parameters in degrees (plate_angle: the clamp plate's mount angle); every other numeric column is a length

def build(package_only=False):
    rows=list(support.ROWS.items())
    header=list(rows[0][1])
    pk.write_csv(PKG/'tables/sizes.csv',['key']+header,[[key]+list(d.values()) for key,d in rows])
    text=['format = "solidcraft-generator/2"',f'id = "{NAME}"',f'name = "MISUMI Economy {NAME}"','license = "CC0-1.0"',f'model = "{NAME}.sc"','[parameters]','raw = { type = "text", min = 1, max = 128, escape = "[ -~]" }',"[[template]]","pattern = '{raw}'"]
    for key,d in rows:
        text += [f'[rows."{key}"]','source = "S1, sources.toml"',f'page = "{d["page"]}"','status = "needs_review"']
    (PKG/'generator.toml').write_text('\n'.join(text)+'\n')
    if package_only: return
    first=support.dimensions(support.Support(rows[0][0],rows[0][1]))
    cols=[k for k,v in first.items() if isinstance(v,(int,float))]
    cmds=[{'command':'parameters.add','params':{'name':k,'expression':str(first[k]),'unit':'deg' if k in ANGLES else 'mm'}} for k in cols]
    symbolic={k:(k if k in cols else v) for k,v in first.items()}
    cmds+=support.geometry(symbolic,'Support','Support',parametric=True)
    extra=support.extras(symbolic,parametric=True)
    cmds+=extra
    features=['Front tapped holes']+[x['params']['name'] for x in extra if x['command'].startswith('solid.')]
    cfg=[]
    for key,d in rows:
        values=support.dimensions(support.Support(key,d))
        v={'param:'+k:str(values[k])+(' deg' if k in ANGLES else ' mm') for k in cols}
        v['suppress:Front tapped holes']=not bool(d['fixed'])
        for feature in features[1:]:
            v['suppress:'+feature]=not bool(d['assembly'] if feature.startswith('Set ') else d['cp'])
        cfg.append((key,v))
    pk.build_model(PKG,NAME+'.sc',cmds,cols,features,cfg,lambda ids:[],rows[0][0])

if __name__=='__main__': build('--package-only' in sys.argv)
