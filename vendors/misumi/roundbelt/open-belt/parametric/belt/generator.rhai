fn no_match(raw) { "Expected catalogue belt code with listed diameter and whole ordering length within its published range; additional options are unsupported" }
fn resolve(fields) {
    let code=fields.raw.to_upper();
    let prefix="E-MBT-N";
    if !code.starts_with(prefix) { return refuse("invalid",no_match(code)); }
    let bits=code.sub_string(prefix.len()).split("-");
    if bits.len()!=2 || bits[0]=="" || bits[1]=="" { return refuse("invalid",no_match(code)); }
    let row=table("sizes",bits[0]);
    if row==() { return refuse("invalid",no_match(code)); }
    for c in bits[1].chars() { if !"0123456789".contains(c) { return refuse("invalid",no_match(code)); } }
    let length=parse_int(bits[1]);
    if length < row.min_length || length > row.max_length { return refuse("invalid",no_match(code)); }
    #{configuration:bits[0],parameters:#{diameter:row.diameter.to_string()+" mm",length:(length*row.scale).to_string()+" mm"},properties:#{part_number:code,description:"MISUMI Economy polyurethane round belt " + code + "; relaxed layout (appearance, approximate)",material:"Polyurethane",surface:""}}
}
fn fields(configuration,parameters) {
    #{raw:"E-MBT-N"+configuration+"-"+(parameters.length/1000).to_int().to_string()}
}
