// Ordering validation is table driven. Length is inner circumference, metres.
fn resolve(fields) {
    let bits = fields.raw.to_upper().split("-");
    if bits.len() != 3 { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); }
    let typ = bits[0];
    let supported = ["CFBUG", "CFBUM", "CFBUW", "CFBUWH", "CFBUGD", "CFBUBD", "CFBVG", "CFBVW", "CFBVGD", "CFBVWD"];
    if !(typ in supported) { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); }
    let ws = bits[1]; let ls = bits[2];
    if ws.len() == 0 || ls.len() == 0 { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); }
    for c in ws.chars() { if c < '0' || c > '9' { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); } }
    let dots = 0;
    for c in ls.chars() { if c == '.' { dots += 1; } else if c < '0' || c > '9' { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); } }
    if dots > 1 || ls.starts_with(".") || ls.ends_with(".") { return refuse("invalid", "Expected a supported catalogue type-W-L; no extra options are supported"); }
    let row = table("types", typ);
    let w = parse_int(ws); let l = parse_float(ls);
    if w < row.width_min || w > row.width_max { return refuse("invalid", "Width must be 10..500 mm in 1 mm increments"); }
    // Check decimal places textually, avoiding binary floating-point step errors.
    let dot = ls.index_of(".");
    let bad_step = false;
    if dot >= 0 && ls.len() > dot + 3 {
        for c in ls.sub_string(dot+3).chars() { if c != '0' { bad_step = true; } }
    }
    if l < row.length_min || l > row.length_max || bad_step { return refuse("invalid", "Inner circumference must be 0.70..20.00 m in 0.01 m increments"); }
    let pn = fields.raw.to_upper();
    let desc = `MISUMI ${typ}, width ${w} mm, inner circumference ${ls} m, thickness ${row.thickness} mm; circular storage layout (appearance, approximate)`;
    #{configuration: typ, parameters: #{width: w, inner: l*1000.0, thickness: row.thickness}, properties: #{part_number: pn, description: desc, material: row.material, type: typ, width: w, length: ls}, provenance: #{source: row.source, page: row.page}}
}
fn fields(configuration, parameters) {
    #{raw: configuration + "-" + parameters.width.to_int().to_string() + "-" + (parameters.inner/1000.0).to_string()}
}
