// Independent table-only resolver; every refusal is shared with the Python grammar.
fn numeric(s) {
    if s=="" || s.starts_with(".") || s.ends_with(".") { return false; }
    let dots=0;
    for c in s.chars() { if c=='.' { dots+=1; } else if !"0123456789".contains(c.to_string()) { return false; } }
    dots<=1
}
fn number_value(x) { if x==() || x.to_string()=="" { 0.0 } else { x.to_float() } }
fn g(x) { let y=x.to_float(); if y==y.floor() { y.to_int().to_string() } else { y.to_string() } }
fn resolve(fields) {
    let code=fields.raw.trim().to_upper();
    let i=0;
    while i<code.len() && !"0123456789".contains(code.sub_string(i,1)) { i+=1; }
    if i==0 || i==code.len() { refuse("invalid","Expected a catalogue prefix, size and ordered dimension options"); }
    let prefix=code.sub_string(0,i); let j=i;
    while j<code.len() && "0123456789".contains(code.sub_string(j,1)) { j+=1; }
    if j<code.len() && code.sub_string(j,1)=="T" { j+=1; }
    let key=code.sub_string(0,j); let tail=code.sub_string(j);
    if tail!="" && !tail.starts_with("-") { refuse("invalid","Expected a catalogue prefix, size and ordered dimension options"); }
    let r=table("sizes",key);
    if r==() { refuse("invalid","Unsupported catalogue type, shape, tolerance or size combination"); }
    let order=if r.order=="" { [] } else { r.order.split("|") };
    let tokens=if tail=="" { [] } else { tail.sub_string(1).split("-") };
    if tokens.len()!=order.len() { refuse("invalid","Required options in order: "+order.join(", ")); }
    let names=["D","P","L","B","E","A","R","C","M","ML","depth","H","T","W","d","d1","h","F","G","PCD","S1","S2","fixing","notch_angle","W_small","thread_ratio","flank_angle"];
    let v=#{};
    for n in names { v[n]=number_value(r[n]); }
    for idx in 0..order.len() {
        let name=order[idx];let token=tokens[idx];
        if name=="position" { if token!="X" && token!="Y" { refuse("invalid","Fixing position must be X or Y"); } v.fixing=if token=="Y" {1.0} else {0.0}; continue; }
        let arg=if name=="number" || name=="length" {token} else if token.starts_with(name) { token.sub_string(name.len()) } else { "" };
        if !numeric(arg) { refuse("invalid","Expected numeric option "+name); }
        let x=parse_float(arg);let field=if name=="number" {"P"} else if name=="length" {"L"} else {name};
        let allowed=if name=="length" {r.length_values} else {r[field+"_values"]};
        if allowed!=() && allowed.to_string()!="" {
            let found=false;
            for a in allowed.to_string().split("|") { if parse_float(a)==x {found=true;} }
            if !found { refuse("invalid",field+" is not a listed catalogue choice"); }
        } else {
            if x<number_value(r[field+"_min"]) || (r[field+"_max"]!=() && r[field+"_max"].to_string()!="" && x>number_value(r[field+"_max"])) { refuse("invalid",field+" is outside the catalogue range"); }
            let step=number_value(r[field+"_step"]);
            if step>0.0 && (x/step-(x/step).round()).abs()>0.000001 { refuse("invalid",field+" must use the catalogue increment"); }
        }
        v[field]=x;
    }
    if r.tip=="taper" && v.E>0.0 && v.P-2.0*v.E*(v.A*3.141592653589793/180.0).tan()<number_value(r.tip_min) {
        refuse("invalid","P - 2 E tan A must be at least "+g(number_value(r.tip_min))+" mm");
    }
    if r.tip=="round-taper" && r.radius_bands!=() && r.radius_bands.to_string()!="" {
        let found=false;
        for text in r.radius_bands.to_string().split(";") {
            let b=text.split(":");
            if v.P>=parse_float(b[0]) && v.P<=parse_float(b[1]) {
                if v.E>=parse_float(b[2]) && v.E<=parse_float(b[3]) {
                    for radius in b[4].split("|") { if v.R==parse_float(radius) {found=true;} }
                }
            }
        }
        if !found { refuse("invalid","E and R must satisfy the P-dependent catalogue table"); }
    }
    if r.tip=="cap" && v.R<v.P/2.0 { refuse("invalid","R must be at least P/2"); }
    if r.tip=="round-cone" && v.R>v.P/2.0 { refuse("invalid","R must be at most P/2"); }
    if r.tip=="truncated" && v.G>v.P { refuse("invalid","G must be at most P"); }
    if r.mount=="screw-z" && v.G>=v.P { refuse("invalid","G must be smaller than P"); }
    if r.polished_min!=() && r.polished_min.to_string()!="" && v.P<number_value(r.polished_min) { refuse("invalid","Polished type requires P at least "+r.polished_min.to_string()); }
    if r.C_short!=() && r.C_short.to_string()!="" && v.L<v.D {v.C=number_value(r.C_short);}
    if r.mount=="threaded-hex" {v.ML=v.thread_ratio*v.M;}
    let parameters=#{};
    for n in names { parameters[n]=g(v[n])+if n=="A" {" deg"} else {" mm"}; }
    parameters.variant=g(table("topologies",key+":"+g(v.M),"variant"));
    #{configuration:key,parameters:parameters,properties:#{part_number:code,material:r.material}}
}
