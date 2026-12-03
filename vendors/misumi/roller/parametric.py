"""Native configuration model and unchanged shared faithfulness harness for rollers."""
from collections import OrderedDict
from pathlib import Path
import csv,json,tempfile
from runtime import registry
from runtime.parametric.kit import build_model, package_files_json
from runtime.parametric.harness import Harness, main as harness_main
from vendors.misumi.roller import model


def groups(rows):
    out=OrderedDict()
    for row in rows:
        recipe=json.loads(row['recipe']); key=model.signature(recipe)
        out.setdefault(key,[]).append(row)
    return list(out.values())


def scratch():
    root=Path(__file__).resolve().parents[3]/'.lane/tmp'
    root.mkdir(parents=True,exist_ok=True)
    tempfile.tempdir=str(root)


def build(folder):
    scratch()
    folder=Path(folder); pkg=folder/'parametric/roller'
    rows=list(model.table(folder).values()); gg=groups(rows)
    cmds=[dict(command='component.create',params=dict(name='Roller'))]
    columns=[]; features=[]; configs={r['code']:{} for r in rows}
    for k,group in enumerate(gg):
        seed=group[0]; recipe=json.loads(seed['recipe']); native,values=model.parameterize(recipe,f'g{k}_')
        for n,v in values.items():
            columns.append(n)
            cmds.append(dict(command='parameters.add',params=dict(name=n,expression=f'{v} mm',unit='mm')))
        # Body names are topology-qualified in the CSV, so alternative bodies never alias.
        for step in native:
            cmds.append(step)
            if step['command'].startswith('solid.'):
                name=step['params']['name']; features.append(name)
                cmds.append(dict(command='timeline.suppress',params=dict(feature=name,suppressed=True)))
        # A suppressed base cannot receive downstream cuts. Seed all geometry together,
        # then suppress after its complete chain has been constructed.
        own={c['params']['name'] for c in native if c['command'].startswith('solid.')}
        cmds=[c for c in cmds if not (c['command']=='timeline.suppress' and c['params']['feature'] in own)]
        cmds.extend(dict(command='timeline.suppress',params=dict(feature=n,suppressed=True)) for n in reversed([c['params']['name'] for c in native if c['command'].startswith('solid.')]))
        own_codes={r['code'] for r in group}
        for row in rows:
            vals=configs[row['code']]
            if row['code'] in own_codes:
                _,nums=model.parameterize(json.loads(row['recipe']),f'g{k}_')
                vals.update({f'param:{n}':f'{v} mm' for n,v in nums.items()})
            for name in own: vals['suppress:'+name]=row['code'] not in own_codes
    build_model(pkg,'roller.sc',cmds,columns,features,list(configs.items()),lambda _:[],rows[0]['code'])
    package_files_json(pkg,folder/'parametric/roller-package.json')


def run(folder):
    scratch()
    folder=Path(folder); pkg=folder/'parametric/roller'
    gen=registry.Generator(folder)
    with (pkg/'tables/sizes.csv').open() as f: rows={r['code']:r for r in csv.DictReader(f)}
    def support(host,res,code):
        # Rebuild support from package tables, never by calling the Python parser.
        return model.Roller(res['properties']['part_number'],rows[res['configuration']])
    h=Harness(folder,pkg,'roller.sc',support,[],[(gen.codes()[0].code,gen.codes()[1].code)] if len(gen.codes())>1 else [],[])
    harness_main(h,gen.id,[])
