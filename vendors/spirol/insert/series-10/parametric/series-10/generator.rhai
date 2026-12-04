fn resolve(fields) {
 let code = fields.raw.to_upper(); code.replace(" ", "");
 let r = table("sizes", code);
 if r == () { return refuse("invalid", "SPIROL catalogue rule: Series 10 offers only the listed thread/length combinations, brass E and plain finish K; no S/L suffix"); }
 #{configuration: code, parameters: #{}, properties: #{part_number: code, description: r.description, material: r.material, surface: "", facts: r}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
fn no_match(raw) { return refuse("invalid", "SPIROL catalogue rule: Series 10 offers only the listed thread/length combinations, brass E and plain finish K; no S/L suffix"); }
