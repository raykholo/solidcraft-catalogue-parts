// SPIROL catalogue-only resolution. Tables are copied from cited data/*.csv.
fn g(v) {
    let f=(v.to_float()*1000000.0).round()/1000000.0;
    if f==f.floor() { f.to_int().to_string() } else { f.to_string() }
}
fn format_error() { "Expected CLDP <diameter> x <length> <M|H|L><B|C|D|W><K|T|R|P|F> (pp.12-13)." }
fn number_ok(s) {
    let digits=0; let dots=0;
    for c in s.chars() {
        if c=='.' { dots+=1; }
        else if "0123456789".contains(c) { digits+=1; }
        else { return false; }
    }
    digits>0 && dots<=1
}
fn selected(key, length, material, finish) {
    let r=table("sizes",key);
    if r==() { return refuse("invalid","Diameter is absent from the selected duty table."); }
    let lr=table("lengths",key+"-"+g(length));
    if lr==() { return refuse("invalid","Diameter/length pairing is absent from the shaded catalogue grid."); }
    if !lr.materials.to_string().contains(material) {
        return refuse("invalid","Material is unavailable in this shaded catalogue grid cell.");
    }
    let special=r.duty.to_string()=="316";
    let factor=if r.units=="inch" { 25.4 } else { 1.0 };
    let L=length*factor;
    let name=""; let finish_name="";
    if special {
        name="SPIROL316:";name+=g(r.nominal);name+="X";name+=g(length);
        finish_name="Special 316 selection; no ordering identifier printed";
    } else {
        let f=table("finishes",finish);
        if f==() { return refuse("invalid",format_error()); }
        if !f.materials.to_string().contains(material) {
            return refuse("invalid","Finish is unavailable for the selected material (p.12).");
        }
        if finish=="T" && r.nominal.to_float()>=table("finish_limits",r.units,"zinc_diameter_exclusive").to_float() {
            return refuse("invalid","Electroplated zinc is unavailable at or above 8 mm or .312 inch (p.13).");
        }
        name="CLDP";name+=g(r.nominal);name+="X";name+=g(length);name+=r.duty;name+=material;name+=finish;
        finish_name=f.name;
    }
    let mat=table("materials",material,"name");
    let outputs=#{part_number:name,source:"S1",page:r.page,length:g(L)};
    for field in ["nominal","od_max","od_min","chamfer_diameter_max","chamfer_length_ref","hole_min","hole_max"] {
        outputs[field]=g(r[field].to_float()*factor);
    }
    let description="SPIROL "+name+"; "+mat+"; "+finish_name+". Pre-installation solid envelope at D maximum; recommended hole "+outputs.hole_min+" to "+outputs.hole_max+" mm. Coil and bore omitted; swaged blend replaced by straight cones (appearance, approximate).";
    outputs.description=description;
    let finish_index="-1"; if !special { finish_index=table("finishes",finish,"index").to_string(); }
    #{configuration:key+"-"+material,parameters:#{length:g(L)+" mm",finish_index:finish_index},
      properties:#{part_number:name,description:description,material:mat,outputs:outputs,
                   facts:#{size_key:key,length:g(length),material:material,finish:finish}}}
}
fn resolve(fields) {
    let raw=fields.raw.to_upper(); let s="";
    for c in raw.chars() { if c!=' ' && c!='\t' && c!='\n' && c!='\r' { s+=c; } }
    if s.starts_with("SPIROL316:") {
        let pair=s.sub_string(10).split("X");
        if pair.len()!=2 { return refuse("invalid",format_error()); }
        if !number_ok(pair[0]) || !number_ok(pair[1]) { return refuse("invalid",format_error()); }
        return selected("316-mm-"+g(parse_float(pair[0])),parse_float(pair[1]),"316","");
    }
    if !s.starts_with("CLDP") || s.len()<9 { return refuse("invalid",format_error()); }
    let duty=s.sub_string(s.len()-3,1); let mat=s.sub_string(s.len()-2,1); let finish=s.sub_string(s.len()-1,1);
    if !["M","H","L"].contains(duty) || !["B","C","D","W"].contains(mat) || !["K","T","R","P","F"].contains(finish) {
        return refuse("invalid",format_error());
    }
    let pair=s.sub_string(4,s.len()-7).split("X");
    if pair.len()!=2 { return refuse("invalid",format_error()); }
    if !number_ok(pair[0]) || !number_ok(pair[1]) { return refuse("invalid",format_error()); }
    let d=parse_float(pair[0]); let length=parse_float(pair[1]);
    let metric=duty+"-mm-"+g(d); let inch=duty+"-inch-"+g(d);
    let key=if table("sizes",metric)!=() {metric} else {inch};
    selected(key,length,mat,finish)
}
fn fields(configuration, parameters) {
    let cfg=table("configurations",configuration);
    let length=parameters.length.to_string(); length.replace(" mm","");
    let r=table("sizes",cfg.size_key);
    let factor=if r.units=="inch" {25.4} else {1.0};
    let ix=parameters.finish_index.to_string();
    let finish="";
    for f in ["K","T","R","P","F"] {
        if table("finishes",f,"index").to_string()==ix { finish=f; }
    }
    let result=selected(cfg.size_key,parse_float(length)/factor,cfg.material.to_string(),finish);
    #{raw:result.properties.part_number}
}

// Batched offline parity checks stay within the host operation and array limits.
fn resolve_many(codes) {
    let out=[];
    for code in codes {
        let r=resolve(#{raw:code});
        let printed=fields(r.configuration,r.parameters);
        out.push(#{resolved:r,printed:printed.raw});
    }
    out
}
