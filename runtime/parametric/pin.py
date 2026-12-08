"""Catalogue-table packaging and model construction for MISUMI pin families.

This module contains no catalogue dimensions. The caller supplies its generator
folder; its data tables remain authoritative for geometry, choices and limits.
"""
import csv
import importlib
import json
import math
from pathlib import Path
from runtime.table import read_csv, num
from runtime.parametric import kit
from runtime.parametric.kit import write_csv


def load(folder):
    from runtime.registry import Generator
    g = Generator(folder)
    return g, g.module('part')


def catalogue(folder):
    g, p = load(folder)
    push = 'threaded' in p.CFG
    raw = read_csv(g.dir/'data/sizes.csv')
    rows = []
    for r in raw:
        r = dict(r)
        r['key'] = r['size'] if push else f"{float(r['pmin'] if p.CFG['fixed'] else r['D']):g}"
        rows.append(r)
    return rows


def write_package(folder, pkg=None):
    g, p = load(folder)
    push = 'threaded' in p.CFG
    pkg = Path(pkg) if pkg else g.dir/'parametric'/g.dir.name
    (pkg/'tables').mkdir(parents=True, exist_ok=True)
    rows = catalogue(folder)
    for name in ('sizes', 'types'):
        data = rows if name == 'sizes' else read_csv(g.dir/'data/types.csv')
        header = (['key']+[k for k in data[0] if k != 'key']) if name == 'sizes' else list(data[0])
        write_csv(pkg/'tables'/f'{name}.csv', header, [[r[k] for k in header] for r in data])
    types = list(p.TYPES)
    tpl = '{typ: '+'|'.join(types)+'}{size}'
    if not push:
        tpl += r'\-'
        if not p.CFG['fixed']:
            tpl += 'P{bore}'+(r'\-W{width}' if p.CFG['slot'] else '')+r'\-L'
        tpl += '{len}'
    manifest = [f'format = "solidcraft-generator/2"',f'id = "{g.dir.name}"',
                f'name = {json.dumps(g.manifest["name"])}','license = "CC0-1.0"','model = "model.sc"','[parameters]',
                'size = { type = "text", min = 1, max = 8, escape = "[0-9A]" }',
                'raw = { type = "text", min = 1, max = 128, escape = "[A-Za-z0-9 _./-]" }']
    for n in ('len','bore','width','P','L','W'):
        manifest += [f'{n} = {{ type = "decimal", min = 0, max = 999999, digits = 6 }}']
    manifest += ['[[template]]',f"pattern = '{tpl}'",'[[template]]',"pattern = '{raw}'"]
    for typ in types:
        for r in rows:
            manifest += [f'[rows."{typ}-{r["key"]}"]',f'source = "S1 {r["page"]}"',f'page = "{r["page"]}"','status = "needs_review"']
    (pkg/'generator.toml').write_text('\n'.join(manifest)+'\n')
    (pkg/'generator.rhai').write_text(resolver(p))
    return pkg


def resolver(p):
    push = 'threaded' in p.CFG
    s = '''// Catalogue-backed resolver; all physical dimensions and limits come from tables.
fn cat(values) { let out=""; for value in values { out+=value.to_string(); } out }
fn step(v,s) { ((v/s)-(v/s).round()).abs()<0.0000001 }
fn g(v) { let n=v.to_float(); if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn no_match(raw) { return refuse("invalid", "Unsupported type, option or ordering syntax; use a catalogue code without alterations") }
fn resolve(f) {
 if !f.contains("typ") { return no_match(f.raw); }
 let t=table("types",f.typ); if t==() { return no_match(""); }
 let r=table("sizes",f.size); if r==() { return refuse("invalid","Unsupported catalogue size"); }
 let code=f.typ+f.size;
 let params=#{};
'''
    if push:
        s += ''' let mat=t.material+"; SUS304 equivalent core";
 let description=cat([code,"; ",mat,"; M",g(r.M),"x",g(r.pitch),"; core axial dimension l1 ",g(r.l1)," mm; flats l2 ",g(r.l2)," mm; nominal dimensions; internal core, thread helix and stud end chamfers (appearance, approximate): not represented"]);
 let facts=#{code:code,typ:f.typ,row:r};
'''
    else:
        s += ' let P='+('r.pmin.to_float()' if p.CFG['fixed'] else 'f.bore.to_float()')+'; let L=f.len.to_float(); let W='+('f.width.to_float()' if p.CFG['slot'] else '0.0')+';\n'
        s += ''' if P<r.pmin || P>r.pmax || !step(P,r.pstep) { return refuse("invalid","P is outside the printed range or increment"); }
 if L<r.lmin || L>r.lmax || !step(L,r.lstep) { return refuse("invalid","L is outside the printed range or increment"); }
'''
        if p.CFG['fixed']:
            s += ' let found=false; for x in r.lengths.to_string().split(" ") { if parse_float(x)==L {found=true;} } if !found {return refuse("invalid","Length is not a catalogue selection");}\n'
        else:
            s += ' if L+r.T>P*(if P<=r.ratio_break {r.ratio_small} else {r.ratio_large})+0.00000001 {return refuse("invalid","L plus T exceeds the catalogue bore-dependent length limit");}\n'
        if p.CFG['slot']:
            s += ' if W<r.wmin || W>=P || !step(W,r.wstep) {return refuse("invalid","W must satisfy the printed minimum, W < P and increment");}\n'
        s += ' code+="-";\n'
        if p.CFG['fixed']:s += ' code+=g(L);\n'
        else:s += ' code+="P"+g(P)+'+('"-W"+g(W)+' if p.CFG['slot'] else '')+'"-L"+g(L);\n'
        s += ''' params=#{P:g(P)+" mm",L:g(L)+" mm",W:g(W)+" mm"};
 let mat=t.material+"; "+t.surface;
 let description=code+": nominal catalogue dimensions ("+r.source+" "+r.page+"); "+mat+". Chamfers, relief and adhesive grooves (appearance, approximate): omitted.";
 let facts=#{code:code,typ:f.typ,row:r,P:P,L:L,W:W};
'''
    s += ''' #{configuration:f.typ+"-"+f.size, parameters:params, properties:#{part_number:code,description:description,material:mat,surface:"Nominal catalogue geometry",facts:facts}}
}
'''
    s += '\n// Inverse mapping for code printing from a configured model.\nfn fields(configuration, parameters) {\n let bits=configuration.split("-");\n let f=#{typ:bits[0]+"-"+bits[1],size:bits[2]};\n'
    if not push:
        s += ' f.len=parse_float(parameters.L.to_string().split(" ")[0]);\n'
        if not p.CFG['fixed']:
            s += ' f.bore=parse_float(parameters.P.to_string().split(" ")[0]);\n'
        if p.CFG['slot']:
            s += ' f.width=parse_float(parameters.W.to_string().split(" ")[0]);\n'
    s += ' f\n}\n'
    return s


def model_plan(folder):
    g, p = load(folder)
    push = 'threaded' in p.CFG
    keys = catalogue(folder)
    fixtures = [p.parse(c.code) for c in g.codes() if c.valid]
    def size(b):return str(b.r['size']) if push else f"{b.P if p.CFG['fixed'] else b.r['D']:g}"
    first = fixtures[0]
    dims = [k for k,v in first.r.items() if isinstance(v,(int,float)) and k != 'size']
    if not push:dims = list(dict.fromkeys(dims+['P','L','W']))
    dims += ['rowno']
    free = set() if push else {'L'} | (set() if p.CFG['fixed'] else {'P'}) | ({'W'} if p.CFG['slot'] else set())
    keynums = {r['key']:i+1 for i,r in enumerate(keys)}
    def values(b):
        v = {k:(b.r[k] if k in b.r else getattr(b,k)) for k in dims if k != 'rowno'}
        v['rowno'] = keynums[size(b)]
        return v
    def command(c,**params):return {'command':c,'params':params}
    cmds = [command('parameters.add',name=k,expression=str(v),unit='' if k == 'rowno' else 'mm') for k,v in values(first).items()]
    cmds += p.commands(first,parametric=True)
    rows = []
    for typ in p.TYPES:
        for raw in keys:
            b = next(b for b in fixtures if b.type == typ and size(b) == raw['key'])
            rows.append((typ+'-'+raw['key'],{'param:'+k:str(v) for k,v in values(b).items()}))
    rules = []
    def rule(rid,condition,effect):
        rules.append({'id':rid,'name':rid+' (published catalogue)', 'condition':condition, 'effect':effect})
    def pc(name,op,value):return {'type':'parameter','parameter':name,'operator':op,'expression':str(value)}
    for raw in keys:
        r = {k:num(v) for k,v in raw.items()}
        n = keynums[raw['key']];condition = pc('rowno','eq',n)
        b = next(b for b in fixtures if size(b) == raw['key'])
        for k,v in values(b).items():
            if k not in free and k != 'rowno':
                rule(f'row-{n}-{k}',condition,{'type':'allow_parameter_values','parameter':k,'expressions':[f'{v} mm']})
        if not push:
            if p.CFG['fixed']:
                rule(f'row-{n}-lengths',condition,{'type':'allow_parameter_values','parameter':'L','expressions':[f'{x} mm' for x in str(r['lengths']).split()]})
            else:
                rule(f'row-{n}-bore',condition,{'type':'parameter_range','parameter':'P','minimum':f'{r["pmin"]} mm','maximum':f'{r["pmax"]} mm'})
                for small in (False,True):
                    cond = {'type':'all','conditions':[condition,pc('P','le' if small else 'gt',f'{r["ratio_break"]} mm')]}
                    ratio = r['ratio_small'] if small else r['ratio_large']
                    rule(f'row-{n}-length-{small}',cond,{'type':'parameter_range','parameter':'L','minimum':f'{r["lmin"]} mm','maximum':f'min({r["lmax"]} mm, P * {ratio} - T)'})
                if p.CFG['slot']:
                    rule(f'row-{n}-width',condition,{'type':'parameter_range','parameter':'W','minimum':f'{r["wmin"]} mm','maximum':f'P - {r["wstep"]} mm'})
            for k,step_name in [('L','lstep')]+([] if p.CFG['fixed'] else [('P','pstep')])+([('W','wstep')] if p.CFG['slot'] else []):
                step=r[step_name]
                expression=f'round({k} / ({step} mm)) * ({step} mm)'
                condition_step={'type':'all','conditions':[condition,pc(k,'ne',expression)]}
                rule(f'row-{n}-{k}-increment',condition_step,{'type':'allow_parameter_values','parameter':k,'expressions':[expression]})
    rule('catalogue-row',{'type':'parameter','parameter':'rowno','operator':'eq','expression':'rowno'},{'type':'allow_parameter_values','parameter':'rowno','expressions':[str(i+1) for i in range(len(keys))]})
    # Unit symbols are reserved model identifiers; catalogue column names stay intact.
    import re
    def alias(value):
        if isinstance(value, str): return re.sub(r"\bm\b", "stud_length", value)
        if isinstance(value, list): return [alias(x) for x in value]
        if isinstance(value, tuple): return tuple(alias(x) for x in value)
        if isinstance(value, dict): return {alias(k): alias(v) for k,v in value.items()}
        return value
    return alias(cmds),alias(dims),alias(rows),alias(rules)


def build(folder, pkg=None):
    pkg = write_package(folder, pkg)
    commands,columns,rows,rules = model_plan(folder)
    kit.build_model(pkg,'model.sc',commands,columns,[],rows,lambda ids:rules,rows[0][0])


def rebuild_pairs(folder):
    """A size-row switch and a free-parameter edit, drawn from real fixtures."""
    g, p = load(folder)
    valid = [c.code for c in g.codes() if c.valid]
    by_type = [c for c in valid if p.parse(c).type == p.parse(valid[0]).type]
    return [(by_type[0], by_type[-1])] if len(by_type)>1 else []


from runtime.parametric.harness import Harness


class PinHarness(Harness):
    """Keep the standard measurements and add edits on an already saved model."""
    def insert(self, code, res, out, tag):
        """Materialize overrides as a configuration row, as in the OFB proof.

        Older releases ignore parameters on insert_design. A working-copy row
        exercises the same model at the same values without pretending that an
        unavailable linked-parameter API is supported.
        """
        from runtime.parametric import cli
        out=Path(out);properties=res['properties'];name=properties['part_number']
        copy=out/(tag+'.model.sc')
        values={'param:'+k:v for k,v in res.get('parameters',{}).items()}
        commands=[{'command':'config.row','params':{'name':name,'from':res['configuration'],'values':values}}]
        _,error=cli(commands,src=self.model,save=copy)
        if error:return None,'config.row: '+str(error)
        host=out/(tag+'.host.sc')
        commands=[{'command':'component.insert_design','params':{'path':str(copy),'configuration':name,'name':name}},
                  {'command':'component.metadata.set','params':{'component':name,'part_number':name,'description':properties['description'],'material':properties['material']}},
                  {'command':'document.metadata.set','params':{'values':{'part_number':name,'description':properties['description']}}}]
        _,error=cli(commands,save=host)
        return (None,'insert_design: '+str(error)) if error else (host,None)

    def run(self, outdir, only=None):
        from runtime.parametric import cli
        from runtime.parametric.harness import measure
        import tempfile
        results = super().run(outdir,only)
        if only:return results
        work = Path(tempfile.mkdtemp())
        entries = [c.code for c in self.gen.codes() if c.valid]
        base = entries[0]
        first, fields = self.resolve(base)
        if first[0] == 'ok' and first[1].get('parameters'):
            original = first[1]
            for target in entries[1:]:
                status, fields = self.resolve(target)
                if status[0] != 'ok':continue
                resolved = status[1]
                if resolved['configuration'] != original['configuration']:continue
                if resolved['parameters'] == original['parameters']:continue
                changed = work/'edited.sc'
                commands = [{'command':'config.activate','params':{'row':original['configuration']}},
                            {'command':'parameters.change','params':{'changes':original['parameters']}},
                            {'command':'parameters.change','params':{'changes':resolved['parameters']}}]
                _,error = cli(commands,src=self.model,save=changed)
                row = {'from':base+' (saved parameter edit)','to':target}
                if error:row['changed']={'error':str(error)}
                else:row['changed']=measure(changed,work,'edited')
                direct,error = self.insert(target,resolved,work,'edit-direct')
                row['direct']={'error':str(error)} if error else measure(direct,work,'edit-direct')
                results['rebuild'].append(row)
                break
        (Path(outdir)/'results.json').write_text(json.dumps(results,indent=1))
        return results
