fn resolve(fields) {
    let code = if fields.raw != () { fields.raw.to_upper() } else { code_template(fields).to_upper() };
    let r = table("sizes", code);
    if r == () { refuse("invalid", "Unsupported ordering combination: choose a published C-SPA/C-SPB B-hub row and its S/N bore option"); }
    #{configuration: code, parameters: #{}, properties: #{part_number: code, material: "S45C equivalent", description: `MISUMI Economy sprocket ${code}; S45C equivalent; nominal bore; tooth flanks, edge breaks and screw depth (appearance, approximate).`}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
