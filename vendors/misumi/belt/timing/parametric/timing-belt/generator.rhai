// All catalogue values come from cited package tables: profiles, belt numbers (lengths) and nominal widths.
// Every listed belt number of a profile is offered in every listed width of that profile.
fn digits(s) {
    if s == "" { return false; }
    for c in s.chars() { if !"0123456789".contains(c) { return false; } }
    true
}
fn g(x) { let f = x.to_float(); if f == f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn no_match() {
    "Expected catalogue endless belt code; open-ended belts and additional options are unsupported"
}
fn prefix_of(code) {
    for p in ["C-HTBN", "C-TTBN", "C-TBN"] { if code.starts_with(p) { return p; } }
    ""
}
fn leading_digits(s) {
    let n = 0;
    for c in s.chars() { if !"0123456789".contains(c) { break; } n += 1; }
    n
}
fn profile_of(rest) {
    for p in ["S2M","S3M","S5M","S8M","H3M","H5M","H8M","MXL","XL","L","H","T5","T10"] { if rest.starts_with(p) { return p; } }
    ""
}
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let prefix = prefix_of(code);
    if prefix == "" { return refuse("invalid", no_match()); }
    let tail = code.sub_string(prefix.len());
    let n = leading_digits(tail);
    if n == 0 { return refuse("invalid", no_match()); }
    let number = tail.sub_string(0, n);
    let rest = tail.sub_string(n);
    let profile = profile_of(rest);
    if profile == "" { return refuse("invalid", no_match()); }
    let suffix = rest.sub_string(profile.len());
    let sep = "";
    if suffix.starts_with("-") { sep = "-"; suffix = suffix.sub_string(1); }
    if !digits(suffix) { return refuse("invalid", no_match()); }
    let row = table("profiles", profile);
    let want = if prefix == "C-TBN" { "" } else { "-" };
    if prefix != row.prefix || sep != want { return refuse("invalid", "Incorrect type prefix or width separator for profile"); }
    let length = table("lengths", profile + ":" + number);
    if length == () { return refuse("invalid", "Belt number not listed in cited catalogue pages"); }
    let width = table("widths", profile + ":" + suffix);
    if width == () { return refuse("invalid", "Nominal width not listed for profile"); }
    let description = "MISUMI Economy " + profile + " endless timing belt, " + g(length.teeth) + " teeth, ";
    description += g(width.width) + " mm wide; tooth contour and circular layout (appearance, approximate)";
    let teeth = length.teeth.to_int();
    let k = (teeth + 499) / 500;
    let repeats = teeth / k;
    let r = teeth % k;
    #{configuration: "Topology " + k + " " + r, parameters: #{
      pitch: g(row.pitch) + " mm", width: g(width.width) + " mm",
      thickness: g(row.thickness) + " mm", tooth_height: g(row.tooth_height) + " mm",
      teeth: teeth.to_string(), repeats: repeats.to_string()}, properties: #{part_number: code,
      description: description, material: "Chloroprene rubber; glass fiber core", surface: "",
      source: row.source, page: row.page}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
