"""Data-only export description shared by the locating-pin catalogue families.

No guarantee gate is bypassed: tools/export-package publishes these descriptions
only after real SolidCraft check results establish the Checked level.
"""
import csv
import re
from runtime.table import read_csv, num
from . import table


def describe(gen):
    part = gen.module('part')
    push = 'threaded' in part.CFG
    sizes = read_csv(gen.dir / 'data/sizes.csv')
    types = read_csv(gen.dir / 'data/types.csv')
    for row in sizes:
        row['key'] = row['size'] if push else f"{float(row['pmin'] if part.CFG['fixed'] else row['D']):g}"
    columns = {k: ('list' if k == 'lengths' else 'text' if k in ('key', 'size', 'source', 'page', 'status') else 'number') for k in sizes[0]}
    tables = {'sizes': table(columns, ['key'], list(columns), [[r[k] for k in columns] for r in sizes]),
              'types': table({k: 'text' for k in types[0]}, ['type'], list(types[0]), [[r[k] for k in types[0]] for r in types])}
    grammar = [{'field': 'typ', 'enum': [r['type'] for r in types]},
               {'field': 'size', 'enum': [r['key'] for r in sizes]}]
    if not push:
        grammar.append({'lit': '-'})
        if not part.CFG['fixed']:
            grammar += [{'lit': 'P'}, {'field': 'P', 'decimal': {'min': 0, 'max': 100, 'digits': 2}}, {'lit': '-'}]
            if part.CFG['slot']:
                grammar += [{'lit': 'W'}, {'field': 'W', 'decimal': {'min': 0, 'max': 100, 'digits': 2}}, {'lit': '-'}]
            grammar += [{'lit': 'L'}]
        grammar += [{'field': 'L', 'decimal': {'min': 0, 'max': 100, 'digits': 2}}]
    sample = next(c.code for c in gen.codes() if c.valid)
    b = part.parse(sample)
    symbolic = part.commands(b, parametric=True)
    dim = [k for k,v in b.r.items() if isinstance(v, (int,float)) and k != 'size']
    if not push:dim = list(dict.fromkeys(dim + ['P','L','W']))
    parsed = set() if push else {'L'} | (set() if part.CFG['fixed'] else {'P'}) | ({'W'} if part.CFG['slot'] else set())
    variables = []
    for k in dim:
        if k in parsed:continue
        expression = 's.pmin' if not push and k == 'P' else '0' if not push and k == 'W' else f's.{k}'
        variables.append({'name': k, 'expr': expression})
    variables += [{'name': 'code', 'expr': 'code_in'},
                  {'name': 'mat', 'expr': 'concat(t.material, "; SUS304 equivalent core")' if push else 'concat(t.material, "; ", t.surface)'}]
    description = ('concat(code, "; ", mat, "; M", M, "x", pitch, "; core axial dimension l1 ", l1, " mm; flats l2 ", l2, " mm; nominal dimensions; internal core, thread helix and stud end chamfers (appearance, approximate): not represented")' if push else
                   'concat(code, ": nominal catalogue dimensions (", s.source, " ", s.page, "); ", mat, ". Chamfers, relief and adhesive grooves (appearance, approximate): omitted.")')
    variables.append({'name':'desc', 'expr':description})
    rules = []
    if not push:
        rules += [{'when':'P < s.pmin || P > s.pmax || abs(P / s.pstep - round(P / s.pstep)) > 0.0000001', 'refuse':'P is outside the printed range or increment'},
                  {'when':'L < s.lmin || L > s.lmax || abs(L / s.lstep - round(L / s.lstep)) > 0.0000001', 'refuse':'L is outside the printed range or increment'}]
        if part.CFG['fixed']:
            rules += [{'when':'!in(concat(L), s.lengths)', 'refuse':'Length is not a catalogue selection'}]
        else:
            rules += [{'when':'L + T > P * (P <= s.ratio_break ? s.ratio_small : s.ratio_large) + 0.00000001', 'refuse':'L plus T exceeds the catalogue bore-dependent length limit'}]
        if part.CFG['slot']:
            rules += [{'when':'W < s.wmin || W >= P || abs(W / s.wstep - round(W / s.wstep)) > 0.0000001', 'refuse':'W must satisfy the printed minimum, W < P and increment'}]
    def substitute(value):
        if isinstance(value, list):return [substitute(v) for v in value]
        if isinstance(value, dict):return {k:substitute(v) for k,v in value.items()}
        if not isinstance(value, str):return value
        if value == b.code:return '${code}'
        if value == b.description:return '${desc}'
        if value == b.material:return '${mat}'
        tokens = set(re.findall(r'[A-Za-z_][A-Za-z_0-9]*', re.sub(r'\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?','',value)))
        if tokens & set(dim) and tokens <= set(dim) | {'sqrt'}:
            return '${'+value+'}'
        return value
    steps = [substitute(cmd) for cmd in symbolic[1:]]
    return {'package': {'grammar': {'alternatives':[grammar], 'refuse':'Unsupported type, option or ordering syntax; use a catalogue code without alterations'},
                        'tables':tables, 'lookups':[{'table':'sizes','as':'s','key':{'key':'size'},'missing':'Unsupported catalogue size'},
                                                   {'table':'types','as':'t','key':{'type':'typ'}}],
                        'vars':variables, 'rules':rules, 'steps':steps, 'insert':{'component':'${code}'}},
            'dimension_vars':dim}
