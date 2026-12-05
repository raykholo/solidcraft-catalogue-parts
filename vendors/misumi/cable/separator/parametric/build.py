import importlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from runtime.parametric.kit import build_model
PKG=HERE/'separator'

def main():
    m=importlib.import_module('vendors.misumi.cable.separator.src.separator')
    rows=m.table();p,cmds=m.parse_build('E-M25.1S')
    for k in ['height','thickness','foot_width']:
        cmds.insert(1,{'command':'parameters.add','params':{'name':k,'expression':str(p.row[k]),'unit':'mm'}})
    for c in cmds:
        if c['command']=='solid.box': c['params'].update(length='foot_width',width='thickness',height='height')
    configs=[(code,{'param:'+k:str(row[k]) for k in ['height','thickness','foot_width']}) for code,row in rows.items()]
    build_model(PKG,'separator.sc',cmds,['height','thickness','foot_width'],[],configs,lambda ids:[],p.code)

if __name__=='__main__':
    main()
