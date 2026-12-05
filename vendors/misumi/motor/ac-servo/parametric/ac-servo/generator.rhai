fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("motors", code);
    if row == () { return refuse("invalid", "Unsupported motor code or option; choose an exact catalogue code from codes.txt"); }
    #{ configuration: code, parameters: #{}, properties: #{part_number: code, description: "MISUMI Economy motor " + code + ". Internals, connectors, cables and edge details (appearance, approximate) omitted. Housing outlines, gearbox thread depth and flat length (appearance, approximate).", material: "Unspecified"} }
}
fn fields(configuration, parameters) { #{raw: configuration} }
