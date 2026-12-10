fn no_match(raw) { "Unsupported catalogue pulley combination" }
fn resolve(fields) {
    let code=fields.raw.to_upper();let row=table("sizes",code);
    if row==() { return refuse("invalid",no_match(code)); }
    #{configuration:code,parameters:#{},properties:#{part_number:code,description:"MISUMI Economy pulley "+code,material:row.material,surface:row.surface}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
