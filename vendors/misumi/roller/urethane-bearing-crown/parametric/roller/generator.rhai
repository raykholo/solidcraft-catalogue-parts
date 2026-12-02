fn resolve(fields) {
    let code = fields.raw.trim().to_upper();
    let description = table("sizes", code, "description");
    if description == () { return refuse("invalid", "Unsupported catalogue code or option; select a listed catalogue combination"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code,
      description: description, material: table("sizes", code, "material"), surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
fn no_match(raw) { "Unsupported catalogue code or option; select a listed catalogue combination" }
