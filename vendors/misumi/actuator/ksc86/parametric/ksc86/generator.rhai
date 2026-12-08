fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("dimensions", code);
    if row == () { return refuse("invalid", "unsupported ordering code, size, base length or option; use a listed catalogue configuration (KS: B1-F0 without sensors; KUA: table length 150 without alterations)"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: "MISUMI Economy single axis actuator " + code, material: "Catalogue mixed materials"}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
