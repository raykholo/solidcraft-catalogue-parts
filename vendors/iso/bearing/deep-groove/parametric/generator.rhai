// Page-specific closures are enumerated in designations; blank DU/DDU speeds are refused.
fn resolve(fields) {
    let c = fields.raw.to_upper(); c.replace(" ", "");
    let designation = table("designations", c);
    if designation == () { return refuse("invalid", "Unlisted bearing size, unavailable closure or unsupported metadata suffix"); }
    let key = designation.dimension_code.to_string();
    let r = table("sizes", key);
    #{configuration: key, parameters: #{}, properties: #{part_number: c,
      description: `ISO deep groove bearing ${c}; nominal catalogue envelope; internals omitted (appearance, approximate)`, material: r.material, surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
fn no_match(raw) { return refuse("invalid", "Unlisted bearing size, unavailable closure or unsupported metadata suffix"); }
