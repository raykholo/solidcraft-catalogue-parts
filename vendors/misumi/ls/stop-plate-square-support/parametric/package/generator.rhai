fn resolve(fields) {
    let code = fields.raw.trim().to_upper();
    let r = table("sizes", code);
    if r == () { refuse("invalid", "Unsupported stop plate size, pitch or option: " + code); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: r.description, material: "Black oxide"}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
