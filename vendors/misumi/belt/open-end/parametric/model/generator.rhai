fn resolve(fields) {
    let code = fields.raw.to_upper();
    let pieces = code.split("-");
    if pieces.len() != 4 || pieces[0] != "E" { return refuse("invalid", "Expected catalogue code"); }
    let key = pieces[2];
    let row = table("sections", key);
    if row == () { return refuse("invalid", "Unsupported profile or nominal width"); }
    let prefix = "E-" + pieces[1];
    let allowed = ["E-LTBOHA","E-LTBONA","E-LTBORA", if ["T5","T10","XL","L","H"].contains(row.profile) { "E-LTTBO" } else { "E-LHTBO" }];
    if !allowed.contains(prefix) { return refuse("invalid", "Unsupported type for profile"); }
    let n = pieces[3];
    if n == "" { return refuse("invalid", "Expected catalogue code"); }
    for c in n.chars() { if !"0123456789".contains(c) { return refuse("invalid", "Expected catalogue code"); } }
    let count = parse_int(n);
    if count < row.min_teeth || count > row.max_teeth { return refuse("invalid", "Tooth count outside published range"); }
    let length = count * row.pitch;
    #{configuration: "E-" + pieces[1] + "-" + key + "-" + row.min_teeth.to_string(),
      parameters: #{length: length.to_string() + " mm"},
      properties: #{part_number: code, description: "MISUMI Economy " + row.profile + " belt; " + length.to_string() + " mm length; tooth contour (appearance, approximate)", material: "Urethane; steel wire; optional nylon fabric", surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
