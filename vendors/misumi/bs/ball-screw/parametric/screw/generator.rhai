// Catalogue lookup and rejection logic; no geometry dimensions are embedded here.
fn g(x) { let f=x.to_float(); if f==f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn resolve(fields) {
    let raw=fields.raw.to_string().to_upper();
    let tokens=raw.split("-");
    if tokens.len()<3 { return refuse("invalid", "Expected TYPE followed by two-digit shaft size, two-digit lead and -integer length"); }
    let base=tokens[0]+"-"+tokens[1];
    let row=table("sizes",base);
    if row==() { return refuse("invalid", "Shaft size / lead / machining type is not in this family catalogue table"); }
    let length=parse_int(tokens[2]);
    let rev=false;
    if tokens.len()>3 {
        if tokens.len()!=4 || tokens[3]!="RLC" || base.starts_with("C-TBS") { return refuse("invalid", "Unsupported alteration; only RLC nut reversal is supported for precision screws"); }
        rev=true;
    }
    if length<row.lmin || length>row.lmax { return refuse("invalid", "Length must be "+g(row.lmin)+".."+g(row.lmax)+" mm in 1 mm increments"); }
    let cfg=base+if rev { "-RLC" } else { "" };
    let description="MISUMI "+row.type+", shaft "+g(row.D)+" mm, lead "+g(row.lead)+" mm; nominal catalogue geometry";
    #{ configuration:cfg, parameters:#{L:g(length)+" mm"}, properties:#{part_number:raw,description:description,material:"S55C equivalent shaft; catalogue steel nut",key:base,reverse:rev,length:length} }
}
fn fields(configuration,parameters) {
    let parts=configuration.split("-");
    let base=parts[0]+"-"+parts[1];
    let length=parameters.L.split(" ")[0];
    #{raw:base+"-"+length+if parts.len()>2 { "-RLC" } else { "" }}
}
