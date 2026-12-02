"""Parametric package writer and faithful model plan for bearing housings."""
import json
from pathlib import Path
from runtime import bearing_housing as bh
from runtime.parametric.build import Spec, Row, build_model
from runtime.parametric.manifest import write_manifest
from runtime.parametric import kit


def specification(folder):
    folder=Path(folder);cat=bh.Catalogue(folder);rows=list(cat.rows.values())
    # Positive catalogue-derived seed dimensions let every optional feature be
    # drawn once before suppression; they are not an ordering configuration.
    defaults={k:max(float(r[k]) for r in rows) for k in bh.PARAMS}
    for k in bh.PARAMS:
        if defaults[k]<=0:defaults[k]=max(float(r['B']) for r in rows)
    defaults['delivery_na']=0
    defaults['fz']=0;defaults['z1']=0;defaults['z2']=defaults['B'];defaults['z3']=2*defaults['B']
    defaults['hc']=max(float(r['hc']) for r in rows)
    defaults['L']=max(defaults['L'],3*defaults['B'])
    # Suppressed seat and cover features still require valid annuli at creation.
    defaults['B3']=defaults['B']
    defaults['bore2']=min(defaults['bore2'],defaults['cd']/2)
    defaults['D1']=max(defaults['D1'],defaults['D']+defaults['B'])
    defaults['K']=defaults['H']*0.8
    defaults['W']=defaults['H']/2
    defaults['P']=defaults['H']*0.75
    defaults['A']=defaults['H']*0.75
    defaults['F']=defaults['H']*0.25
    defaults['cb']=max(defaults['cb'],defaults['hd']*1.5)
    defaults['T']=defaults['L']
    seed=dict(rows[0],**defaults);seed['count']=max(int(r['count']) for r in rows)
    units=bh.features(seed,symbolic=True)
    names={n for u in units for n in u.names}
    configs={r['code']:Row({k:str(r[k]) for k in bh.PARAMS},names-bh.suppression(r)) for r in rows}
    # Keep parameters related on ordinary saved-design length edits.
    # The resolver supplies all dimensions atomically for ordered parts.
    return Spec(name=folder.name,component='Bearing housing',params=[(k,str(defaults[k]),'' if k=='delivery_na' else 'mm',k+' from the catalogue table') for k in bh.PARAMS],derived=[],units=units,rows=configs,first_values=False)


def write_package(folder):
    import shutil
    folder=Path(folder);pkg=folder/'parametric'/folder.name;pkg.mkdir(parents=True,exist_ok=True)
    (pkg/'tables').mkdir(exist_ok=True)
    shutil.copyfile(folder/'data/parts.csv',pkg/'tables/parts.csv')
    text=f'format = "solidcraft-generator/2"\nid = "{folder.name}"\nname = "MISUMI Economy {folder.name}"\nlicense = "CC0-1.0"\nmodel = "{folder.name}.sc"\n\n[[template]]\npattern = "{{raw}}"\n'
    cat=bh.Catalogue(folder)
    for r in cat.rows.values():text+=f'\n[rows."{r["code"]}"]\nsource = "{r["source"]}"\npage = "{r["page"]}"\nstatus = "verified"\n'
    write_manifest(pkg/'generator.toml',text,{'raw':{'type':'text','min':1,'max':128,'escape':'[ -~]'}})
    # Package source and table have a durable export even before the .sc build.
    # This is the same format consumed by the shared parametric runner.
    (pkg/'generator.rhai').write_text(RHAI)
    return pkg


def build(folder,package_only=False):
    import os
    folder=Path(folder);pkg=write_package(folder)
    if not package_only:build_model(specification(folder),pkg,os.environ.get('SC_CLI','solidcraft-cli'))


def part_from_result(R,res,code):
    row=dict(R.tables['parts'][res['configuration']]);row.update(res['properties']['dimensions'])
    return bh.Housing(res['properties']['part_number'],row)


def run(folder):
    folder=Path(folder);cat=bh.Catalogue(folder)
    sample=next(c.code for c in __import__('runtime.registry',fromlist=['Generator']).Generator(folder).codes() if c.valid)
    kit.main(kit.Gen(gid='misumi.bearing.'+folder.name,sample=sample,pkg=folder/'parametric'/folder.name,model=folder.name+'.sc',part_from_result=part_from_result))

RHAI = r'''// Table values, refusal text and metadata mirror the Python catalogue adapter.
fn digits(s) {
    if s.len()==0 { return false; }
    for ch in s.chars() { if !(ch in "0123456789".chars()) { return false; } }
    true
}
fn resolve(fields) {
    let raw = fields.raw.trim().to_upper();
    let key = raw; let na = false;
    if key.ends_with("-NA") { key = key.sub_string(0,key.len()-3); na = true; }
    let row = table("parts",key); let cfg = key;
    if row == () {
        let bits = key.split("-");
        // MISUMI configurable pilot: E-LBGFRL<size>ZZ-L[-S].
        if bits.len() >= 3 && bits.len() <= 4 {
            cfg = bits[0]+"-"+bits[1];
            row = table("parts",cfg);
            if row != () && row.Lmin > 0 && digits(bits[2]) && (bits.len()==3 || digits(bits[3])) {
                let lv = parse_int(bits[2]);
                let sv = if bits.len()==4 { parse_int(bits[3]) } else { row.Smin };
                if lv < row.Lmin || lv > row.Lmax || sv < row.Smin || sv > row.Smax || sv+row.T > lv { row = (); }
                else { row.L=lv;row.fz=sv;row.z2=lv-row.B; }
            } else { row = (); }
        }
    } else if row.Lmin > 0 { row = (); }
    if row == () || (na && row.allow_na == 0) {
        refuse("invalid","Unsupported bearing housing code, size or option; use a catalogue combination listed by this family");
    }
    row.delivery_na = if na { 1 } else { 0 };
    let dims = #{}; let params = #{};
    for k in PARAMETER_NAMES {
        dims[k] = row[k]; params[k] = row[k].to_string()+(if k=="delivery_na" { "" } else { " mm" });
    }
    let desc = "MISUMI Economy "+raw+"; "+row.material+"; "+row.surface+"; bearing envelopes only; omitted internals, grooves, seals and fasteners (appearance, approximate).";
    #{configuration:cfg,parameters:params,properties:#{part_number:raw,description:desc,material:row.material,dimensions:dims}}
}
fn fields(configuration, parameters) {
    let row = table("parts",configuration);
    let na = if parse_int(parameters.delivery_na.split(" ")[0])==1 { "-NA" } else { "" };
    if row.Lmin > 0 {
        let l = parse_int(parameters.L.split(" ")[0]);let s = parse_int(parameters.fz.split(" ")[0]);
        #{raw:configuration+"-"+l.to_string()+"-"+s.to_string()+na}
    } else { #{raw:configuration+na} }
}
'''.replace('PARAMETER_NAMES',json.dumps(bh.PARAMS))
