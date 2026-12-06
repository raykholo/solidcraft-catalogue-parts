// Only tables generated from the manufacturer catalogue supply dimensions.
fn g(x) { let f=x.to_float(); if f==f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn decimal(s) {
    if s.len()==0 || s.starts_with(".") || s.ends_with(".") { return false; }
    let dots=0;
    for c in s.chars() { if c=='.' { dots+=1; } else if !"0123456789".contains(c) { return false; } }
    dots<=1
}
fn shape() { return refuse("invalid", "Expected 1R<diameter>-<lead><turns>-FSW-<thread length>-<total length>-<deviation>; only unmachined, single-start, right-hand FSW is supported"); }
fn describe(code, manufacturing) {
    `HIWIN FSW ${manufacturing} ballscrew ${code}; nominal unmachined shaft and single flanged nut. Nut position and bore (appearance, approximate). Ball circuits, grooves, tubes, wipers and oil hole omitted. Lead deviation is ordering metadata, not simulated.`
}
fn resolve(fields) {
    let raw=fields.raw; raw.trim(); let rolled=raw.to_lower().ends_with(" rolled");
    if rolled { raw=raw.sub_string(0,raw.len()-7); raw.trim(); }
    let p=raw.to_upper().split("-");
    if p.len()!=6 { shape(); }
    if !p[0].starts_with("1R") || p[2]!="FSW" { shape(); }
    for i in [3,4,5] { if !decimal(p[i]) { shape(); } }
    let model=p[0].sub_string(2)+"-"+p[1];
    let mode=if rolled { "rolled" } else { "ground" };
    let key=mode+"-"+model;
    let r=table("nuts",key);
    if r==() { return refuse("invalid", "FSW model is not tabulated for the selected manufacturing process"); }
    let threaded_length=parse_float(p[3]); let length=parse_float(p[4]); let deviation=parse_float(p[5]);
    if threaded_length!=length { return refuse("not_modelled", "Unequal thread and total lengths require end machining; not supported"); }
    if length<=0 || length<r.L.to_float() { return refuse("invalid", "Shaft length must be positive and contain the complete nut"); }
    let code="1R"+model+"-FSW-"+g(threaded_length)+"-"+g(length)+"-"+g(deviation);
    #{configuration:key,parameters:#{length:g(length)+" mm",deviation:g(deviation)},properties:#{part_number:code,description:describe(code,mode),material:"",key:key,length:length,deviation:deviation,rolled:rolled}}
}
fn fields(configuration, parameters) {
    let r=table("nuts",configuration);
    let length=g(parse_float(parameters.length.split(" ")[0]));
    let deviation=g(parse_float(parameters.deviation));
    let raw="1R"+r.model+"-FSW-"+length;
    raw+="-"+length+"-"+deviation;
    if r.manufacturing=="rolled" { raw+=" rolled"; }
    #{raw:raw}
}
