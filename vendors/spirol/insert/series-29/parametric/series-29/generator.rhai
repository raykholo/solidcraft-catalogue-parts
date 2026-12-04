fn resolve(fields) {
 let code = fields.raw.to_upper(); code.replace(" ", "");
 let r = table("sizes", code);
 if r == () { return refuse("invalid", "SPIROL catalogue rule: select a listed series/thread/length S or L combination and material A or E with plain finish K; Series 14 is brass only and M8 has no short length"); }
 #{configuration: code, parameters: #{}, properties: #{part_number: code, description: r.description, material: r.material, surface: "", facts: r}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
fn no_match(raw) { return refuse("invalid", "SPIROL catalogue rule: select a listed series/thread/length S or L combination and material A or E with plain finish K; Series 14 is brass only and M8 has no short length"); }
