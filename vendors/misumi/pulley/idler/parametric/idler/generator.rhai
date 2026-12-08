fn message() { "Unsupported ordering code or option: select an exact catalogue row from codes.txt" }
fn no_match(raw) { message() }
fn canonical(raw) {
    let trimmed = raw; trimmed.trim();
    let s=trimmed.to_upper();
    if table("sizes", s) != () { return s; }
    let bits=s.split("-");
    if bits.len()==3 && !bits[1].ends_with("W") && !bits[1].contains("FB") {
        return bits[0]+"-"+bits[1]+bits[2];
    }
    s
}
fn resolve(fields) {
    let code=canonical(fields.raw);
    let r=table("sizes",code);
    if r==() { return refuse("invalid",message()); }
    let m=r.type.sub_string(2,1);
    let material=if m=="A" || m=="K" { "Aluminium alloy" } else if m=="S" { "Stainless steel" } else { "Steel" };
    let surface=if r.type=="E-AKTFW" || m=="K" { "Hard anodized" } else if m=="A" { "Clear anodized" } else if m=="B" { "Black oxide" } else if m=="M" { "Electroless nickel plating" } else { "Uncoated" };
    let description="MISUMI Economy idler "+code+"; tooth groove shape, flange section and bearing internals (appearance, approximate)";
    #{configuration:code,parameters:#{},properties:#{part_number:code,
      description:description,material:material,surface:surface}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
