#!/usr/bin/env python3
"""Build one parametric model with table-selected shape/drive and thread alternatives."""
import argparse,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
import pkgfiles
PKG=HERE/pkgfiles.PKG
from runtime.parametric.build import Spec,Unit,Row,run
from runtime.parametric import build as shared


def spec():
    s=pkgfiles.module();parts=list(s.all_parts())
    seed=s.parse('CC-socket-head-M6x30-HEX');defaults=s.parameters(seed)
    defaults['cup_floor']=defaults['cup']/2*s.APP['cup_III_floor_ratio']
    params=[(k,str(v),'', 'six-lobe radius ratio') if k=='valley' else (k,str(v),'mm','catalogue/appearance column '+k) for k,v in defaults.items()]
    V={k:k for k in defaults};units=[];groups={};thread_groups=[]
    for style,drive in pkgfiles.variants():
        tag=style+'-'+drive;body='Screw '+tag
        commands=s.geometry(style,drive,V,body);names=[]
        for cmd in commands:
            p=cmd['params']
            if 'name' in p:p['name']+=' '+tag;names.append(p['name'])
        base=set(names);thread_names=[]
        for d in s.THREADS:
            if not any(pkgfiles.variant(b)==(style,drive) and b.d==d for b in parts):continue
            name='Thread '+tag+'-M'+format(d,'g')
            commands.append({'command':'solid.thread','params':{'face':[12,float(seed.thread['D_max'])/2,0],
                'designation':f'M{d:g}','extent':'length','length':'tl','from':[0,'Dt/2',0],'name':name}})
            commands.append({'command':'timeline.suppress','params':{'feature':name,'suppressed':True}})
            names.append(name);thread_names.append(name)
            groups[(style,drive,d)]=base|{name}
        units.append(Unit(commands,names,temp=True))
        thread_groups.append(('thread_'+tag.replace('-','_'),thread_names))
    allnames=set().union(*(set(u.names) for u in units));rows={}
    for b in parts:
        style,drive=pkgfiles.variant(b)
        rows[b.canonical.upper()]=Row(s.parameters(b),allnames-groups[style,drive,b.d])
    # Adopt shared table-selected cosmetic thread designations only after the
    # runtime's behavioral probe proves that geometry and thread both rebuild.
    from runtime.parametric.capabilities import supports_thread_parameter
    if supports_thread_parameter():
        from runtime.parametric.thread_table import adopt
        values=[(key, {**{'param:'+k:v for k,v in row.cells.items()},
                       **{'suppress:'+n:n in row.suppress for n in allnames}}) for key,row in rows.items()]
        for unit,group in zip(units,thread_groups):
            commands,columns,names,values=adopt(unit.cmds,[],unit.names,values,[group])
            for cmd in commands:
                if cmd['command']=='parameters.add':
                    p=cmd['params'];params.append((p['name'],p['expression'],p['unit'],'catalogue thread designation'))
            unit.cmds=[c for c in commands if c['command']!='parameters.add'];unit.names=names
        rows={key:Row({k.removeprefix('param:'):v for k,v in value.items() if k.startswith('param:')},
                      {k.removeprefix('suppress:') for k,v in value.items() if k.startswith('suppress:') and v})
              for key,value in values}
    return Spec('camcar-metric',params,[],units,rows,None,'Camcar metric screw',first_values=False)


def main():
    scratch=ROOT/'.lane/tmp';scratch.mkdir(parents=True,exist_ok=True)
    os.environ['TMPDIR']=str(scratch)
    __import__('tempfile').tempdir=str(scratch)
    ap=argparse.ArgumentParser();ap.add_argument('--out',default=str(HERE));ap.add_argument('--tables-only',action='store_true');a=ap.parse_args()
    build(a.out,a.tables_only)


def build(out=HERE, tables_only=False):
    """Write the package into out; build the model too unless tables_only. SolidCraft runs go through this module's
    run, so a command capture can stub them."""
    pkg=Path(out)/pkgfiles.PKG;pkgfiles.write(pkg)
    if not tables_only:shared.build_model(spec(),pkg,os.environ.get('SC_CLI','solidcraft-cli'),lambda *a,**k: run(*a,**k))

if __name__=='__main__':main()
