"""Declarative FSW package; export remains gated on real Checked evidence."""
import importlib,re
from . import table


def code_with_options(code,opts):
    return code+(' rolled' if opts.get('rolled') else '')


def python_code(code):
    return (code[:-7],{'rolled':True}) if code.endswith(' rolled') else (code,{})


def describe(gen):
    h=importlib.import_module(gen.pkg+'.housing')
    dims=['d','D','L','F','T','E','X','Y','Z','S','body_reduction_min']
    header=['key','manufacturing','model']+dims+['source','page','status']
    rows=list(h.ROWS.values())
    columns={k:('number' if k in dims else 'text') for k in header}
    tables={'nuts':table(columns,['key'],header,[[r[k] for k in header] for r in rows])}
    models=sorted({r['model'] for r in rows})
    def dec(n):return {'field':n,'decimal':{'min':0,'max':1000000,'digits':6}}
    grammar=[{'lit':'1R'},{'field':'model','enum':models},{'lit':'-FSW-'},dec('thread_length'),{'lit':'-'},dec('length'),{'lit':'-'},dec('deviation'),
             {'optional':[{'lit':' '},{'field':'rolled','enum':['rolled']}],'default':{'rolled':''}}]
    q=lambda s:'"'+s+'"'
    vars_=[{'name':'code','expr':'concat("1R", model, "-FSW-", thread_length, "-", length, "-", deviation)'},
           {'name':'nut_z','expr':'(length - s.L) / 2'},
           {'name':'desc','expr':'concat("HIWIN FSW ", mode, " ballscrew ", code, "; nominal unmachined shaft and single flanged nut. Nut position and bore (appearance, approximate). Ball circuits, grooves, tubes, wipers and oil hole omitted. Lead deviation is ordering metadata, not simulated.")'}]
    def expression(s):
        return '${'+re.sub(r'\b(?:'+ '|'.join(dims) +r')\b',lambda m:'s.'+m[0],s)+'}'
    geom=h.geometry(rows[0],'length','nut_z',symbolic=True)
    for c in geom:
        p=c['params']
        for k in ['diameter','height']:
            if isinstance(p.get(k),str):p[k]=expression(p[k])
        p['base']=[expression(v) if isinstance(v,str) else v for v in p['base']]
    steps=geom+[
        {'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${desc}'}},
        {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${desc}'}}}]
    pkg={'grammar':{'alternatives':[grammar],'refuse':h.SHAPE},'tables':tables,
         'defaults':{'mode':'rolled == "rolled" ? "rolled" : "ground"','row_key':'concat(mode, "-", model)'},
         'lookups':[{'table':'nuts','as':'s','key':{'key':'row_key'},'missing':h.MISSING}],
         'vars':vars_,'rules':[{'when':'thread_length != length','refuse':h.ENDS,'kind':'not_modelled'},
                               {'when':'length <= 0 || length < s.L','refuse':h.LENGTH}],
         'steps':steps,'insert':{'component':'${code}'}}
    return {'package':pkg,'dimension_vars':['length']}
