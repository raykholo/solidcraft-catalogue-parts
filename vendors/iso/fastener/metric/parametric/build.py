#!/usr/bin/env python3
"""One table-selected parametric model; no host geometry runs during source export."""
from pathlib import Path
import sys,os,argparse
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(HERE))
from runtime.metric_thread import COARSE_PITCH
def designation(d):
    # SolidCraft knows coarse pitches up to M64; above that the ISO 261 pitch is given explicitly.
    return f"M{d:g}" if d <= 64 else f"M{d:g}x{COARSE_PITCH[d]:g}"
import pkgfiles
from runtime.parametric.build import Spec,Unit,Row,run
from runtime.parametric import build as shared
PKG=HERE/'metric'
def spec():
 s=pkgfiles.module();seed=s.parse('ISO 4762 M6x20');defaults=s.parameters(seed);defaults['L']=20
 params=[(k,str(v),'mm','Catalogue or isolated appearance input '+k) for k,v in defaults.items()]
 V={k:k for k in defaults};units=[];groups={};rows={}
 for sys,f,d in s.TABLE:
  key=f'{sys}-{f}-{d:g}';r=s.TABLE[sys,f,d]
  # One thread alternative per designation, with fixed literal face support.
  b=next(b for b in s.all_parts() if b.key==key and (b.L>=20 or f in ('4032','7089')))
  v=s.parameters(b);body='Fastener '+key;cmds=s.geometry(f,V,body)
  names=[]
  for cmd in cmds:
   if 'name' in cmd['params']:cmd['params']['name']+=' '+key;names.append(cmd['params']['name'])
  if f!='7089' and d in COARSE_PITCH:
   radius=defaults['bore']/2 if f=='4032' else defaults['D']/2
   tl='H' if f=='4032' else 'L-H' if f=='10642' else 'L'
   if float(r['B']):tl=f'min({tl}, B)'
   name='Thread '+key
   cmds.append(dict(command='solid.thread',params=dict(face=[min(1,b.tl/2),radius,0],designation=designation(d),extent='length',length=tl,**{'from':[0,radius,0]},name=name)));names.append(name)
  units.append(Unit(cmds,names,temp=True));groups[key]=set(names);rows[key]=Row(v,set())
 allnames=set().union(*groups.values())
 for key,row in rows.items():row.suppress=allnames-groups[key]
 return Spec('metric',params,[],units,rows,None,'ISO metric fastener',first_values=False)
def build(out=HERE,tables_only=False):
 pkg=Path(out)/'metric';pkgfiles.write(pkg)
 if not tables_only:shared.build_model(spec(),pkg,os.environ.get('SC_CLI','solidcraft-cli'),lambda *a,**k:run(*a,**k))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--tables-only',action='store_true');ap.add_argument('--out',default=str(HERE));a=ap.parse_args();build(a.out,a.tables_only)
if __name__=='__main__':main()
