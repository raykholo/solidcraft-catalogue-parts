// Independent ordering-code resolver. All catalogue values come from tables.
fn bad_shape() { return refuse("invalid", "Expected catalogue type, integer diameter and length, followed by the printed end fields"); }
fn digits(s) {
    if s == "" { return false; }
    for c in s.chars() { if !"0123456789".contains(c) { return false; } }
    true
}
fn g(x) { x.to_float().to_int().to_string() }
fn rule(n) { table("rules", n).value }
fn offered(v, list) { list.to_string().split("|").contains(g(v)) }
fn end_fields(k) {
    if k == "one-tapped" { ["M"] }
    else if k == "both-tapped" { ["M", "N"] }
    else if k == "one-stepped" { ["P", "F"] }
    else if k == "both-stepped" { ["P", "F", "Q", "E"] }
    else if k == "threaded" { ["P", "F", "M", "B"] }
    else if k == "threaded-tapped" { ["P", "F", "M", "B", "N"] }
    else { [] }
}
fn resolve(fields) {
    let c=fields.raw; c.trim(); c=c.to_upper();
    let parts=c.split("-");
    if parts.len()<3 || parts[0]!="E" { return bad_shape(); }
    let head=parts[1];
    if head.len()<5 { return bad_shape(); }
    let typ="E-"+head.sub_string(0,4);
    let ds=head.sub_string(4);
    if !digits(ds) || !digits(parts[2]) { return bad_shape(); }
    let letters=typ.sub_string(2);
    if !letters.starts_with("B") || !"SK".contains(letters.sub_string(1,1)) || !"SHFJDBK".contains(letters.sub_string(2,1)) || !"SM".contains(letters.sub_string(3,1)) { return bad_shape(); }
    for i in 3..parts.len() {
        if parts[i]=="" { return bad_shape(); }
        for ch in parts[i].chars() { if !"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789".contains(ch) { return bad_shape(); } }
    }
    let key=typ+g(parse_int(ds));
    let r=table("sizes",key);
    if r==() { return refuse("invalid","No catalogue row for this type and diameter"); }
    let p=#{L:parse_int(parts[2]),M:0,N:0,P:0,F:0,Q:0,E:0,B:0,nuts:1};
    if p.L<r.lmin || p.L>r.lmax { return refuse("invalid","Length outside the catalogue range"); }
    let k=r.kind;
    let names=end_fields(k);
    let cursor=3;
    for n in names {
        if cursor>=parts.len() || !parts[cursor].starts_with(n) || !digits(parts[cursor].sub_string(n.len())) {
            return refuse("invalid","Required end option "+n+" is missing or out of order");
        }
        p[n]=parse_int(parts[cursor].sub_string(n.len()));cursor+=1;
    }
    for n in names {
        let selection=if n=="P" || n=="Q" { r.steps } else if n=="M" && k.contains("threaded") { r.external } else if n=="M" || n=="N" { r.threads } else { () };
        if selection!=() && !offered(p[n],selection) { return refuse("invalid",n+" is not in the catalogue selection for this diameter"); }
    }
    if p.F>0 {
        let minimum=if k.contains("threaded") { rule("threaded_step_min") } else { rule("step_min") };
        let ends=[[p.P,p.F]];
        if p.Q>0 { ends.push([p.Q,p.E]); }
        for pair in ends {
            let maximum=if pair[0]==rule("special_diameter") { rule("special_length_max") } else { pair[0]*rule("step_length_factor") };
            if pair[1]<minimum || pair[1]>maximum { return refuse("invalid","Step length outside the catalogue range"); }
        }
    } else if names.contains("P") { return refuse("invalid","Step length outside the catalogue range"); }
    if k.contains("threaded") {
        let maximum=if p.M==rule("special_diameter") { rule("special_length_max") } else { p.M*rule("step_length_factor") };
        if p.B<rule("thread_length_min") || p.B>maximum || p.F<p.B+rule("shoulder_margin") {
            return refuse("invalid","Thread length must satisfy the catalogue B range and F >= B + 2");
        }
        if p.M>p.P { return refuse("invalid","External thread diameter M must not exceed P"); }
    }
    let seen=[];
    let plated=false;
    for i in cursor..parts.len() {
        let t=parts[i];
        if seen.contains(t) { return refuse("invalid","Duplicate alteration "+t); }
        seen.push(t);
        if t!="NTW" && t!="NKR" { return refuse("invalid","Unsupported alteration "+t); }
    }
    if seen.contains("NTW") { p.nuts=2; }
    plated=seen.contains("NKR");
    if p.F+p.E+p.nuts*r.L1>p.L { return refuse("invalid","The unmachined shaft span must accommodate the selected nuts"); }
    let values=#{};
    for n in ["L","M","N","P","F","Q","E","B"] { values[n]=g(p[n])+" mm"; }
    values.nuts=g(p.nuts);
    values.plated=if plated { "1" } else { "0" };
    let description="MISUMI Economy ball spline nominal envelope. Shaft: SUJ2 equivalent; nut: SCR420 equivalent; 58HRC~; grade N. Spline tracks, keys, seals and lubrication details omitted (appearance, approximate). Nut axial placement (appearance, approximate).";
    if plated { description+=" Nickel plating (appearance, approximate)."; }
    #{configuration:key,parameters:values,properties:#{part_number:c,description:description,material:"Shaft: SUJ2 equivalent; nut: SCR420 equivalent; 58HRC~; grade N",surface:if plated {"nickel plating"} else {"-"},facts:p,plated:plated}}
}
fn fields(configuration, parameters) {
    let r=table("sizes",configuration);
    let c=r.type+g(r.D)+"-"+g(parse_float(parameters.L.split(" ")[0]));
    for n in end_fields(r.kind) { c+="-"+n+g(parse_float(parameters[n].split(" ")[0])); }
    if parameters.nuts=="2" { c+="-NTW"; }
    // Plating does not change the native geometry; retain it in a text parameter.
    if parameters.plated=="1" { c+="-NKR"; }
    #{raw:c}
}
