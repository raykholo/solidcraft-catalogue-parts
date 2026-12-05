fn no_match(raw) {
    "Unsupported support-unit code or option; use a listed catalogue code without SET or alterations."
}
fn resolve(fields) {
    if fields.raw != () { return refuse("invalid", no_match(fields.raw)); }
    let code = fields.code.to_upper();
    let d = table("dims", code);
    if d == () { return refuse("invalid", no_match(code)); }
    #{configuration: code, parameters: #{},
      properties: #{part_number: code,
        description: "MISUMI Economy ball screw support housing " + code + "; S45C equivalent; Black Oxide. Internal bearings and loose accessories omitted.",
        material: "S45C equivalent", surface: "Black Oxide"}}
}
