// Exact catalogue ordering-code lookup. Dimensions are only read from tables.
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let r = table("sizes", code);
    if r == () { return refuse("invalid", "Unsupported catalogue size or option; use a listed ordering code"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code,
      description: code+"; catalogue mounting geometry; internals omitted (appearance, approximate)",
      material: "Steel", surface: "", facts: r}}
}
fn no_match(raw) { "Unsupported catalogue size or option; use a listed ordering code" }
