fn check_ma(p,r) {
    let ok=false;
    let choices=r.MA.to_string().split("|");
    for x in choices { if p.MA==decimal(x) { ok=true; } }
    if !ok { reject(); }
    let key=p.MA.to_int().to_string();
    let lim=table("tap_clearance",key);
    let length=p.Y+p.F;
    if r.kind=="shaft-tap" && length<lim.minimum { reject(); }
    let remaining=length-2*p.MA;
    if r.kind=="shaft-screw-tap" && remaining<r.tmin { reject(); }
}
fn check_shaft(p,r,allowed) {
    if !whole(p.Y) { reject(); }
    for name in allowed { if !whole(p[name]) { reject(); } }
    if p.Y<r.Ymin || p.Y>r.Ymax { reject(); }
    if p.F<r.Fmin || p.F>r.Fmax { reject(); }
    if r.type.contains("XN") { if p.N<r.Nmin || p.N>r.Nmax { reject(); } }
    if r.MA!=0 { check_ma(p,r); }
}
fn check_flat(p) {
    if !whole(p.F) || !whole(p.E) { reject(); }
    if p.E<1 || p.E>50 { reject(); }
    if p.F!=0 { if p.F<2 || p.F>p.L/2 { reject(); } }
    if p.F+p.E>p.L { reject(); }
}
fn check_pin(p,r) {
    if p.L<r.lmin || p.L>r.lmax { reject(); }
    let steps=p.L/r.step;
    if !whole(steps) { reject(); }
    if r.kind=="set-flat" { check_flat(p); }
}
fn description(code,r) {
    let text=code+"; "; text+=r.material; text+="; "; text+=r.surface;
    text+="; diameter tolerance "; text+=r.tolerance; text+=" (";
    text+=fixed3(r.upper); text+="/"; text+=fixed3(r.lower);
    text+=" mm); nominal catalogue dimensions.";
    text
}
fn fixed3(x) {
    let n=(x.to_float().abs()*1000.0).round().to_int();
    let tail=(n%1000).to_string();while tail.len()<3 { tail="0"+tail; }
    let sign="";if x<0 { sign="-"; }
    sign+(n/1000).to_string()+"."+tail
}
fn g(x) { let f=x.to_float();if f==f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn reject() { return refuse("invalid", "Unsupported ordering code or option combination; select a type, size, length and options from the catalogue table"); }
fn decimal(s) {
    if s == "" { reject(); }
    let dots=0; let digits=0;
    for c in s.chars() { if c == '.' { dots+=1; } else if "0123456789".contains(c) { digits+=1; } else { reject(); } }
    if dots>1 || digits==0 || s.starts_with(".") || s.ends_with(".") { reject(); }
    s.parse_float()
}
fn whole(x) { (x-x.round()).abs()<0.0000001 }
fn resolve(fields) {
    let code=fields.raw; code.trim(); code=code.to_upper(); let t=code.split("-");
    if t.len()<3 { reject(); }
    let key=t[0]+"-"+t[1]; let r=table("configurations",key);
    if r==() { reject(); }
    let shaft=r.kind.starts_with("shaft");
    let p=#{L:r.lmin,Y:r.Ymin,F:r.F,N:r.N,MA:0,E:r.E};
    let length=decimal(t[2]);if shaft { p.Y=length; } else { p.L=length; }
    let opts=#{};
    for i in 3..t.len() {
        let token=t[i];let name="";let text="";
        if token.starts_with("MA") { name="MA";text=token.sub_string(2); }
        else if token.starts_with("F") || token.starts_with("N") || token.starts_with("E") { name=token.sub_string(0,1);text=token.sub_string(1); }
        else { reject(); }
        if name in opts { reject(); } opts[name]=decimal(text);
    }
    let allowed=[];
    if shaft { allowed.push("F");if r.type.contains("XN") { allowed.push("N"); } if r.MA!=0 { allowed.push("MA"); } }
    else if r.kind=="set-flat" { allowed=["F","E"]; }
    if opts.len()!=allowed.len() { reject(); }
    for name in allowed { if !(name in opts) { reject(); } p[name]=opts[name]; }
    if shaft { check_shaft(p,r,allowed); } else { check_pin(p,r); }
    p.wrench_span=p.Y;if p.Y>=r.flat_threshold { p.wrench_span=r.flat_length; }
    p.tip=r.N; p.mount_length=r.M*1.5;
    if r.type.contains("XN") { p.mount_length=p.N; }
    let desc=description(code,r);
    for name in p.keys() { p[name]=g(p[name]); }
    #{description:desc,configuration:key,parameters:p,properties:#{part_number:code,description:desc,material:r.material,surface:r.surface},provenance:#{source:r.source,page:r.page}}
}
fn code(fields) { let raw=fields.raw; raw.trim(); raw.to_upper() }

fn describe(fields) { resolve(fields).properties.description }
fn no_match(raw) { "Unsupported ordering code or option combination; select a type, size, length and options from the catalogue table" }
