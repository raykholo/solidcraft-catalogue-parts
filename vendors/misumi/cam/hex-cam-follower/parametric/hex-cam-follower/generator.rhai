fn resolve(fields) {
    let code = fields.raw.to_upper();
    let row = table("sizes", code);
    if row == () { refuse("invalid", "Unsupported catalogue selection or option; choose an available code from data/sizes.csv"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: row.description, material: row.material, surface: ""}}
}
fn no_match(raw) { refuse("invalid", "Unsupported catalogue selection or option; choose an available code from data/sizes.csv"); }
