"""Ball screw package descriptions; table dimensions and shared native command geometry."""
import importlib.util
from runtime.table import num,read_csv
from . import table

def describe(gen):
    path=gen.dir/'parametric/build.py'
    spec=importlib.util.spec_from_file_location('ball_screw_parametric_export',path)
    build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
    module=gen.module('screw');E=build.E
    raw=read_csv(gen.dir/'data/sizes.csv')
    def kind(r):
        if r['type']=='E-KBS':return 'mini'
        if r['type']=='E-KLR':return 'lr-collar' if float(r['collar_L']) else ('lr2' if r['holes']=='2' else 'lr4')
        if float(r['cb_D']):return 'counterbored'
        return 'normal'+r['holes']
    header=['key','kind']+list(raw[0])
    data=[[f"{r['type']}{int(r['size']):02}{int(r['lead']):02}",kind(r)]+list(r.values()) for r in raw]
    columns={k:('text' if k in ['key','kind','type','source','page','status'] else 'number') for k in header}
    steps=[]
    def convert(x):
        if isinstance(x,E):return '${'+x.expr+'}'
        if isinstance(x,list):return [convert(v) for v in x]
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        return x
    seen=set()
    for original in raw:
        k=kind(original)
        if k in seen:continue
        seen.add(k)
        for reverse in [False,True]:
            if reverse and original['type'].startswith('C-TBS'):continue
            row={n:(E(num(v),'s.'+n) if columns[n]=='number' else v) for n,v in original.items()}
            # Branch topology follows the row class; dimensions remain expressions.
            part=module.Screw('${code}',E(300,'length'),row,reverse)
            for command in module.commands(part):
                # Package insertion already emits the model's initial component.
                if command['command']=='component.create':continue
                command=convert(command)
                command['when']=f's.kind == "{k}" && reversal == "'+('RLC' if reverse else '')+'"'
                if command['command']=='solid.thread':
                    command['params']['designation']='M${s.fixed_D}x${s.thread_pitch}'
                if command['command']=='component.metadata.set':command['params']['description']='${desc}'
                if command['command']=='document.metadata.set':command['params']['values']['description']='${desc}'
                steps.append(command)
    return {'dimension_vars':['length'], 'package':{
        'grammar':{'alternatives':[[{'field':'base','enum':[r[0] for r in data]},{'lit':'-'},{'field':'length','decimal':{'min':0,'max':100000,'digits':0}},
                                  {'optional':[{'lit':'-'},{'field':'reversal','enum':['RLC']}],'default':{'reversal':''}}]],'refuse':'Expected a catalogue ball screw code TYPEsizelead-length, optionally -RLC'},
        'tables':{'sizes':table(columns,['key'],header,data)},'lookups':[{'table':'sizes','as':'s','key':{'key':'base'}}],
        'vars':[{'name':'code','expr':'concat(base, "-", length, reversal == "" ? "" : "-RLC")'},
                {'name':'desc','expr':'concat("MISUMI ", s.type, ", shaft ", s.D, " mm, lead ", s.lead, " mm; nominal catalogue geometry")'}],
        'rules':[{'when':'length < s.lmin || length > s.lmax','refuse':'Length must be {s.lmin}..{s.lmax} mm in 1 mm increments'},
                 {'when':'reversal == "RLC" && (s.type == "C-TBSE" || s.type == "C-TBSB")','refuse':'Unsupported alteration; only RLC nut reversal is supported for precision screws'}],
        'steps':steps,'insert':{'component':'${code}'}}}
