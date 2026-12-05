"""Offline preparation and catalogue/package parity checks (no engine required)."""
from pathlib import Path
import json
from runtime import registry
from runtime.schema import validate
from runtime.package import Package,diff,Refusal
from vendors.misumi.roller.parametric_support import prepare
from runtime.package_export.misumi_roller import describe


def main():
    errors=[]
    root=Path(__file__).resolve().parents[3]
    import py_compile
    compiled=root/'.lane/compiled';compiled.mkdir(parents=True,exist_ok=True)
    source_files=list((root/'vendors/misumi/roller').rglob('*.py'))+list((root/'runtime/package_export').glob('misumi_roller*.py'))+[root/'tools/test-parametric-runtime']
    for source in source_files:
        py_compile.compile(str(source),cfile=str(compiled/('_'.join(source.relative_to(root).parts)+'.pyc')),doraise=True)
    print('Python compilation passed:',len(source_files),'files',flush=True)
    for folder in (root/'vendors/misumi/roller').glob('*/generator.toml'):
        g=registry.Generator(folder.parent);print(g.id,flush=True)
        prepare(g.dir)
        for error in validate(g.manifest,json.loads((root/'schema/generator.schema.json').read_text())):errors.append((g.id,error))
        import tomllib
        for error in validate(tomllib.loads((g.dir/'sources.toml').read_text()),json.loads((root/'schema/sources.schema.json').read_text())):errors.append((g.id,error))
        body=describe(g)['package'];pkg=Package(dict(format='solidcraft-generator/1',id=g.id.replace('.','-'),name=g.manifest['name'],**body))
        for error in pkg.validate(json.loads((root/'schema/generator-package.schema.json').read_text())):errors.append((g.id,error))
        for c in g.codes():
            try:part,cmds=g.build(c.code,**c.opts);py=True
            except ValueError:py=False
            except Exception as exc:errors.append((c.code,repr(exc)));continue
            if py!=c.valid:errors.append((c.code,'Python validity differs from codes.txt'))
            try:env,commands=pkg.run(c.code);pa=True
            except Refusal:pa=False
            except Exception as exc:errors.append((c.code,'package '+repr(exc)));continue
            if py!=pa:errors.append((c.code,'package validity differs'))
            if py and pa:
                differences=diff(cmds,commands)
                if differences:errors.append((c.code,str(differences)[:400]))
        print('fixtures',len(g.codes()),flush=True)
    print(json.dumps(errors,indent=1),flush=True)
    return bool(errors)




def emit_bundle():
    """Print generated text artifacts for transport back from an offline worker."""
    import base64,zlib
    root=Path(__file__).resolve().parents[3]
    files={}
    for manifest in (root/'vendors/misumi/roller').glob('*/generator.toml'):
        folder=manifest.parent
        paths=[folder/'PROVENANCE.md']+list((folder/'parametric'/folder.name).rglob('*'))
        for p in paths:
            if p.is_file() and p.suffix in ('.toml','.rhai','.csv','.md'):
                files[str(p.relative_to(root))]=p.read_text()
    print('ROLLER_ARTIFACTS '+base64.b64encode(zlib.compress(json.dumps(files).encode())).decode(),flush=True)


if __name__=='__main__':
    import sys,subprocess
    try:status=main()
    except Exception as exc:
        import traceback
        traceback.print_exc();status=True
        # Preparation remains useful even when an export description fails.
        for manifest in Path('vendors/misumi/roller').glob('*/generator.toml'):prepare(manifest.parent)
    if '--regenerate' in sys.argv:
        root=Path(__file__).resolve().parents[3]
        for manifest in (root/'vendors/misumi/roller').glob('*/generator.toml'):
            for tool in ('provenance','export-package'):
                result=subprocess.run([sys.executable,str(root/'tools'/tool),str(manifest.parent)],cwd=root)
                status=bool(status or result.returncode)
        for tool in ('build-index','lint'):
            result=subprocess.run([sys.executable,str(root/'tools'/tool)],cwd=root)
            status=bool(status or result.returncode)
    if '--bundle' in sys.argv:emit_bundle()
    raise SystemExit(status)
