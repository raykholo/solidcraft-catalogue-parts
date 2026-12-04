"""Export the native parametric package tables and provenance from catalogue data."""
from pathlib import Path
import csv
import json
import shutil
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[5]))
from runtime.table import read_csv


def write(pkg, folder):
    pkg, folder = Path(pkg), Path(folder)
    (pkg/'tables').mkdir(parents=True,exist_ok=True)
    rows=read_csv(folder/'data/sizes.csv')
    # Keep ordering fields textual (00, 01 and A suffixes must round-trip).
    for r in rows:
        if folder.name=='lock-nut':
            import re
            r['type'], r['size'] = re.fullmatch(r'(C-ANAW|C-AN|C-FM|E-ELNS|E-ELN)(.+)',r['code']).groups()
        elif folder.name=='shaft-screw':
            r['type']='C-BMSB';r['size']=r['code'][6:]
        else:
            r['size']=r['key']
        r['description_tail']='; '+r['material']+'; '+r['surface']
        if folder.name=='shaft-screw':
            r['description_tail']+=f'; shaft tolerance {float(r["shaft_tol_lower"]):g}/{float(r["shaft_tol_upper"]):g} mm; shoulder R <= {float(r["root_Rmax"]):g} mm'
        if folder.name=='outer-ring-spacer':
            f=lambda k:f'{float(r[k]):+g}'
            r['description_tail']+=f'; D tolerance {f("Dtol_lower")}/{f("Dtol_upper")}; d tolerance {f("dtol_lower")}/{f("dtol_upper")}; L tolerance {f("Ltol_lower")}/{f("Ltol_upper")} mm'
        r['description_tail']+='; nominal geometry; unspecified edge treatment and thread pilot (appearance, approximate)'
    with (pkg/'tables/sizes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    shutil.copyfile(folder/'data/appearance.csv',pkg/'tables/appearance.csv')
    kinds={'lock-nut':[r'{type: C-ANAW|C-AN|C-FM|E-ELNS|E-ELN}{size: 00|01|02|03|04|05|06|07|08|09|10|12|15|17|20-1|20|24|25|30|35|40|45|50|55|60}'],
           'shaft-screw':[r'{type: C-BMSB}{diameter: int 0..99}\-{length: int 0..999}'],
           'outer-ring-spacer':[r'{type: E-CLBSB|E-CLBSM|E-CLBSS|E-CLBTB|E-CLBTM|E-CLBTS|E-CLBS|E-CLBT}{diameter: int 0..99}[{variant: A}]\-{length: decimal 0..1000 digits 6}']}
    text=f'format = "solidcraft-generator/2"\nid = "{folder.name}"\nname = "MISUMI bearing {folder.name}"\nlicense = "CC0-1.0"\nmodel = "{folder.name}.sc"\n'
    text+='\n[parameters]\nraw = { type = "text", min = 1, max = 128, escape = "[A-Za-z0-9.-]" }\n'
    for pattern in kinds[folder.name]+['{raw}']:
        text+='\n[[template]]\npattern = '+"'" + pattern + "'"+'\n'
    # TOML literal strings must contain the actual separator escape, not Python repr's doubled slash.
    text=text.replace('\\\\','\\')
    for r in rows:
        text+='\n[rows.'+json.dumps(r['code'])+']\nsource = "MISUMI FA Economy series Products Catalog 2025, S1"\npage = '+json.dumps(r['page'])+'\nstatus = "needs_review"\nnote = "Published catalogue row; see guarantee for approximate appearance."\n'
    (pkg/'generator.toml').write_text(text)
    # Copy the authored resolver when exporting to a temporary package folder.
    authored=folder/'parametric'/folder.name/'generator.rhai'
    if authored.resolve() != (pkg/'generator.rhai').resolve():
        shutil.copyfile(authored,pkg/'generator.rhai')


if __name__=='__main__':
    folder=Path(__file__).resolve().parents[1]
    write(folder/'parametric'/folder.name,folder)
