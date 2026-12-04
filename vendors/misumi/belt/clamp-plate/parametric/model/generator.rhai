fn resolve(fields) {
    let code = fields.raw.to_upper();
    if !code.starts_with("C-TBCR-") { return refuse("invalid", "Expected catalogue clamp code"); }
    let row = table("plates", code.sub_string(7));
    if row == () { return refuse("invalid", "Unsupported profile or width"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: "MISUMI Economy clamp plate; teeth (appearance, approximate)", material: "Aluminum alloy; clear anodized", surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
