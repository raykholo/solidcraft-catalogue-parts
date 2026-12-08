fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let r = table("sizes", code);
    if r == () { return refuse("invalid", "Unsupported catalogue size, length or option: " + fields.raw); }
    let desc = code + ": nominal catalogue geometry. Rolling elements, tracks, seals and edge breaks (appearance, approximate): omitted.";
    #{configuration: code, parameters: #{}, properties: #{part_number: code, description: desc, material: r.material, facts: r}}
}
fn no_match(raw) { return refuse("invalid", "Unsupported catalogue size, length or option: " + raw); }
