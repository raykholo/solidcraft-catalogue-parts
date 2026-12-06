"""Continuous standard-interface envelope package description."""
import re
from runtime.table import read_csv
from . import table

def describe(gen):
    f=gen.module('frame')
    rows=read_csv(gen.dir/'data/frames.csv')
    header=list(rows[0]); numeric=[k for k in header if k not in ('source','page','status')]
    columns={k:'number' if k in numeric else 'text' for k in header}
    # The parser's frame field is a number, matching the numeric table key.
    keys=[k for k in numeric if k not in ('frame','min_l','max_l')]
    cmds=f.geometry({k:k for k in keys},'length',True,True)
    sample = f.geometry({k: float(rows[0][k]) for k in keys}, 40.0, True, True)
    def expression(value, example):
        if isinstance(value, list):
            return [expression(v, e) for v, e in zip(value, example)]
        if not isinstance(value, str):
            return value
        if not isinstance(example, str):
            return '${' + value + '}'
        # geometry() deliberately emits expression text, including Python float
        # spelling. Keep that text rather than evaluating the arithmetic.
        def substitute(match):
            name = match[0]
            return '${concat(' + name + ', ' + name + ' % 1 == 0 ? ".0" : "")}'
        return re.sub(r'\b(?:' + '|'.join(keys + ['length']) + r')\b', substitute, value)
    steps=[]
    for cmd, example in zip(cmds, sample):
        p={k: expression(v, example['params'][k]) if k in ('diameter','height','length','width','base','corner','distance','points') else v for k,v in cmd['params'].items()}
        item=dict(command=cmd['command'],params=p)
        if p.get('name')=='Shaft flat': item['when']='option == "D"'
        if p.get('name')=='Rear shaft': item['when']='option == "DS"'
        steps.append(item)
    steps.append(dict(command='component.metadata.set', params=dict(
        component='${code}', part_number='${code}', description='${description}',
        material='Unspecified')))
    grammar=[{'lit':'NEMA'},{'field':'frame','int':{'min':17,'max':23}},{'lit':'-'},{'field':'length','decimal':{'min':0,'max':1000,'digits':6}},{'optional':[{'lit':'-'},{'field':'option','enum':['DS','D','R']}],'default':{'option':'R'}}]
    # Include the spaced / X and mm forms accepted by the Python parser.
    alternatives = []
    for prefix in ('NEMA', 'NEMA '):
        for separator in ('-', ' ', ' x '):
            for unit in ('', 'mm'):
                tokens = [dict(grammar[0], lit=prefix, nocase=True), grammar[1],
                          dict(lit=separator, nocase=True), grammar[3]]
                if unit:
                    tokens.append(dict(lit=unit, nocase=True))
                tokens.append(grammar[4])
                alternatives.append(tokens)
    variables = [dict(name=k, expr='s.'+k) for k in keys]
    variables += [dict(name='code', expr='concat("NEMA", frame, "-", length, "-", option)'),
                  dict(name='description', expr='concat("NEMA ", frame, " mounting interface; ", length, " mm plain envelope; lead exit (appearance, approximate)")')]
    return {'package':dict(grammar=dict(alternatives=alternatives,refuse='Use NEMA17-40 or NEMA23-56 with optional D/R/DS'),tables={'frames':table(columns,['frame'],header,[[r[k] for k in header] for r in rows])},lookups=[dict(table='frames',key={'frame':'frame'},**{'as':'s'},missing='Supported frames are 17 and 23')],vars=variables,rules=[dict(when='length < s.min_l || length > s.max_l',refuse='Length outside printed envelope bounds')],steps=steps,insert={'component':'${code}'}),'dimension_vars':['length']+keys}
