fn resolve(fields) {
 let code = fields.raw; code.trim(); code = code.to_upper();
 let r = table("codes", code);
 if r == () { return no_match(code); }
 #{configuration: code, parameters: #{}, properties: #{part_number: code, description: r.description, material: r.material, surface: "", facts: r}}
}
fn describe(configuration, parameters) {
 let r = table("codes", configuration);
 #{part_number: configuration, description: r.description, material: r.material, surface: ""}
}
fn no_match(raw) { return refuse("invalid", "Unsupported idler code, PD/R combination or option; starred rows are standard only. Bolt and nut additions are not specified."); }
