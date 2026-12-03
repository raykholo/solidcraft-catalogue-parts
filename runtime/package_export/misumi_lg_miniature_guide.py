"""Table-only package export for the MISUMI Economy miniature rail sets."""
from types import SimpleNamespace
from runtime.table import read_csv, num
from . import table


class Expression:
    """An expression with a numeric truth value for catalogue topology choices."""
    def __init__(self, text, value=1): self.text,self.value=text,value
    def __str__(self): return '${'+self.text+'}'
    def __bool__(self): return bool(self.value)
    def calc(self, other, op):
        text=other.text if isinstance(other,Expression) else str(other)
        return Expression('('+self.text+') '+op+' ('+text+')')
    def __add__(self,x):return self.calc(x,'+')
    def __sub__(self,x):return self.calc(x,'-')
    def __truediv__(self,x):return self.calc(x,'/')
    def __neg__(self):return Expression('-('+self.text+')')


def describe(gen):
    build=gen.module('build');raw=read_csv(gen.dir/'data/dimensions.csv')
    header=list(raw[0]);rows=[{k:num(v) for k,v in r.items()} for r in raw]
    numeric={k for k in header if isinstance(rows[0][k],(int,float)) and k!='key'}
    columns={k:'number' if k in numeric else 'text' for k in header}
    data=table(columns,['key'],header,[[r[k] for k in header] for r in raw])
    def convert(x):
        if isinstance(x,Expression):return str(x)
        if isinstance(x,list):return [convert(v) for v in x]
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        return x
    variants={}
    for row in rows:variants.setdefault((bool(row['C']),bool(row['WB'])),row)
    steps=[]
    for (four,pair),row in variants.items():
        d={k:Expression('d.'+k,v) if k in numeric else v for k,v in row.items()}
        d['thread']='${d.thread}'
        s=SimpleNamespace(code='${code}',d=d,length=Expression('length'),holes=Expression('holes'),end=Expression('end'))
        condition=('d.C > 0' if four else 'd.C == 0')+' && '+('d.WB > 0' if pair else 'd.WB == 0')
        for command in build.commands(s):
            if command['command'] in ('component.create','component.metadata.set','document.metadata.set'):continue  # insert.component makes the component
            steps.append({**convert(command),'when':condition})
    steps += [{'command':'component.metadata.set','params':{'component':'${code}','part_number':'${code}','description':'${desc}','material':'${mat}'}},
              {'command':'document.metadata.set','params':{'values':{'part_number':'${code}','description':'${desc}'}}}]
    stem='MLGW' if build.WIDE else 'MLG'
    package={
        'grammar':{'alternatives':[[{'lit':'E-'},{'field':'material','enum':['G','S']},{'lit':stem},
            {'field':'key','enum':[str(r['key']) for r in rows]},{'lit':'-'},
            {'field':'length','int':{'min':0,'max':999999}},
            {'optional':[{'lit':'-'},{'field':'options','chars':'alnum','min_len':1,'max_len':64}],'default':{'options':''}}]],'refuse':'expected catalogue set code'},
        'tables':{'dimensions':data},
        'lookups':[{'table':'dimensions','as':'d','key':{'key':'key'},'missing':'block style is not offered in this family'}],
        'vars':[{'name':'code','expr':'code_in'},
                {'name':'holes','expr':'max(2, ceil((length - d.E_threshold) / d.P) + 2)'},
                {'name':'end','expr':'(length - (holes - 1) * d.P) / 2'},
                {'name':'desc','expr':'concat("MISUMI Economy miniature guide; ",code,"; plain caps and channel (appearance, approximate)")'},
                {'name':'mat','expr':'material == "S" ? "Stainless steel block; stainless steel rail" : "Stainless steel block; carbon steel rail, vacuum chromium plated"'}],
        'rules':[{'when':'options != "" && options != "ZF" && options != "Z1" && options != "Z2"','refuse':'unsupported alteration: only ZF, Z1 and Z2 preload metadata are supported'},
                 {'when':'length < d.min_length || length > d.max_length','refuse':'length outside catalogue range'}],
        'steps':steps,'insert':{'component':'${code}'}}
    return {'package':package,'dimension_vars':['length','holes','end']}
