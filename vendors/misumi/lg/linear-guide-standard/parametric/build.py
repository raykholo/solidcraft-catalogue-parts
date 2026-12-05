"""Build catalogue configuration rows with the same geometry commands as Python."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime import registry
from runtime.parametric import kit as pk
G=next(g for g in registry.generators() if g.dir.resolve()==HERE.parent)
b=G.module('build')
PKG = HERE / 'guide'

def build():
    first=next(iter(b.TABLE)); d=b.TABLE[first]
    TYPE=b.TYPE;SUFFIX=b.SUFFIX
    code='E-'+TYPE+first+SUFFIX+'-'+str(int(d['min_length']))
    s=b.parse(code);cmds=b.commands(s)
    cmds=[c for c in cmds if c['command'] not in ('component.metadata.set','browser.visibility')]
    # Literal thread designations remain compatible with hosts lacking text-driven threads.
    base=next(c for c in cmds if c['params'].get('name')=='Block threads');cmds.remove(base)
    features=['Rail','Rail bore','Rail pattern']; threads=[]
    for size,row in b.TABLE.items():
     name='Thread '+size;threads.append(name)
     cmds.append({'command':'solid.hole','params':dict(base['params'],thread=row['thread'],name=name)})
     cmds.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
    features+=threads
    names=['W','B','L1','C','depth','W1','H','H2','d','D','h','P','HR','length','end','holes']
    rows=[]
    for size,d in b.TABLE.items():
     for kind in ('set','block'):
      block=kind=='block';length=0 if block else int(d['min_length']);s=b.parse('E-'+TYPE+size+SUFFIX+('B' if block else '-'+str(length)))
      values={**d,'length':max(length,d['min_length']),'end':b.parse('E-'+TYPE+size+SUFFIX+'-'+str(int(d['min_length']))).end,'holes':max(2,s.holes)}
      v={'param:'+k:str(values[k])+('' if k=='holes' else ' mm') for k in names}
      v.update({'suppress:'+f:block for f in features[:3]})
      v.update({'suppress:'+f:f!='Thread '+size for f in threads})
      rows.append((size+'-'+kind,v))
    pk.build_model(PKG,'guide.sc',cmds,names,features,rows,lambda ids:[],rows[0][0])

if __name__ == '__main__':
    build()
