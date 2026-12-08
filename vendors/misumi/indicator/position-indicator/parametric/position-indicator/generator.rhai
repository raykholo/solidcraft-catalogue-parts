// Catalogue tables are the sole dimensional input. No Python parser is called.
fn grammar() { "Expected E-DPNR3, E-DPNR3-CSE10 or E-DSTR3-10; unsupported indicator type or option" }
fn no_match(raw) { grammar() }
fn resolve(fields) {
    let raw = fields.raw; raw.trim();
    let code = raw.to_upper();
    let parts = code.split("-");
    if parts.len() < 2 || parts.len() > 3 || parts[0] != "E" || parts[1].len() < 5 {
        return refuse("invalid", grammar());
    }
    let typ = "E-" + parts[1].sub_string(0,4);
    let d = table("sizes", typ);
    if d == () { return refuse("invalid", grammar()); }
    let pitch = parts[1].sub_string(4);
    for ch in pitch.chars() {
        if !"0123456789".contains(ch) { return refuse("invalid", grammar()); }
    }
    let opt = "";
    if parts.len() == 3 {
        opt = parts[2];
        if opt == "" { return refuse("invalid", grammar()); }
        for ch in opt.chars() {
            if !"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789".contains(ch) { return refuse("invalid", grammar()); }
        }
    }
    let speed = table("options", pitch);
    if speed == () { return refuse("invalid", "Spindle pitch must be 1 through 5"); }
    let bore = d.bore;
    let sleeve = ();
    let key = typ + "-bare";
    if typ.sub_string(3,1) == "P" {
        if opt != "" {
            sleeve = table("collars", opt);
            if sleeve == () { return refuse("invalid", "Steel collar option must be CSE6, CSE8, CSE10 or CSE12"); }
            key = typ + "-" + opt;
        }
    } else {
        let br = table("bores", opt);
        if br == () { return refuse("invalid", "Stainless collar requires bore selection 6, 8, 10, 12 or 14"); }
        bore = br.bore;
        key = typ + "-" + opt;
    }
    let description = "MISUMI " + code + "; nominal F7 bore; housing contour (appearance, approximate)";
    let material = "ABS / SUS304";
    if typ.sub_string(3,1) == "P" { material = "ABS / steel"; }
    #{configuration:key, parameters:#{}, properties:#{part_number:code, description:description,
      material:material, surface:"", type_name:typ, pitch:pitch, bore:bore, sleeve:sleeve,
      source:d.source, page:d.page}}
}
