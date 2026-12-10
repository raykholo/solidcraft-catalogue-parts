fn no_match(raw) { "Unsupported catalogue clamp pulley combination; choose a listed type, pitch diameter, groove radius and bore" }
fn resolve(fields) {
    let code=fields.raw.to_upper();
    let row=table("sizes",code);
    if row==() { return refuse("invalid",no_match(code)); }
    #{configuration:code,parameters:#{},properties:#{part_number:code,description:"MISUMI Economy clamp pulley "+code+"; nominal H8 bore before slitting; accessory finish (appearance, approximate)",material:row.material,surface:row.surface}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
