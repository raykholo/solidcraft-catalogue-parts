fn no_match(raw) { "Unsupported separator type or option" }
fn resolve(fields) {
    let code = fields.raw.to_upper();
    if !(code in ["E-M25.1S", "C-M15.1S", "C-M20.1S", "C-M32.1S"]) { return refuse("invalid", "Unsupported separator type or option"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: "MISUMI cable carrier separator (appearance, approximate)", material: "PA", surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
