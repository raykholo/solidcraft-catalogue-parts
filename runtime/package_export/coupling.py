"""Compact table-only export of the MISUMI coupling feature plans.

The existing Checked gate remains authoritative; no unchecked package is published.
"""
import re
from . import table

def describe(gen):
    co=gen.module('coupling');parts=[co.parse(c.code) for c in gen.codes() if c.valid]
    params=list(co.values(parts[0]));vary={'left','right','m_left','m_right','offset_left','offset_right','midbore'}
    sizes={};config=[]
    for p in parts:
        key=co.row_code(p.row);v=co.values(p)
        if key not in sizes:
            pre,suffix=p.description.split(p.code,1)
            sizes[key]=dict(key=key,**{k:v[k] for k in params if k not in vary},description_prefix=pre,description_suffix=suffix,material=p.material,source=p.row['source'],page=p.row['page'],status='derived',note='Derived join of published sizes and explicitly approximate appearance parameters; see data/appearance.csv')
        config.append(dict(code=p.code,size=key,**{k:v[k] for k in params if k in vary},source=p.row['source'],page=p.row['page'],status='derived',note='Derived join of published sizes and explicitly approximate appearance parameters; see data/appearance.csv'))
    def tab(rows,numeric,key):
        cols={k:'number' if k in numeric else 'text' for k in rows[0]}
        return table(cols,[key],list(cols),[[r[k] for k in cols] for r in rows])
    steps=[{'command':'parameters.add','params':{'name':k,'expression':'${concat("", '+k+')}','unit':'' if k in ('clamp','extra','count','flexure_count') or k.endswith('_ratio') else 'mm'}} for k in params]
    for u in co.plan():
        when=None
        if u.names:
            n=u.names[0]
            if n=='Neck':when='body_length - sleeve_length - flange_length > 0.0000001'
            elif n.startswith('Clamp screw '):when='count >= '+re.search(r'\d+',n)[0]
            elif n.endswith('disc pack (appearance, approximate)'):when='length - 2 * hub - midlen > 0.0000001'
            elif 'clamp slit' in n:when='clamp == 1'
            else:
                side,kind,m=re.fullmatch(r'(left|right) (clamp|set X|set Y|extra) M([\d.]+)',n).groups()
                cond='clamp == 1' if kind=='clamp' else 'clamp == 0' if kind.startswith('set') else 'extra == 1'
                when=f'm_{side} == {m} && {cond}'
        for cmd in u.cmds:steps.append(dict(cmd,when=when) if when else cmd)
    steps += [co.c('component.metadata.set',component='${code}',part_number='${code}',description='${description}',material='${s.material}'),co.c('document.metadata.set',values=dict(part_number='${code}',description='${description}'))]
    pkg=dict(grammar={'alternatives':[[{'field':'raw','enum':[p.code for p in parts]}]],'refuse':'No published size or invalid ordering grammar'},
        tables={'configurations':tab(config,vary,'code'),'sizes':tab(list(sizes.values()),set(params)-vary,'key')},
        lookups=[{'table':'configurations','as':'r','key':{'code':'raw'}},{'table':'sizes','as':'s','key':{'key':'r.size'}}],
        vars=[{'name':k,'expr':('r.' if k in vary else 's.')+k} for k in params]+[{'name':'description','expr':'concat(s.description_prefix, code, s.description_suffix)'}],steps=steps,insert={'component':'${code}'})
    return {'package':pkg,'dimension_vars':['od','length','left','right']}
