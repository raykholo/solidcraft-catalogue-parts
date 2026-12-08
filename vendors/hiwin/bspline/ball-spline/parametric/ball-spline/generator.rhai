// Only the manufacturer's nuts table supplies catalogue dimensions.
fn shape() {
    return refuse("invalid", "Expected SP-<size>-[<count>]RS|FS-<groove>-<length>-C|H|P-S; hollow shafts and special options are not modelled");
}
fn no_match(raw) { shape() }
fn description(code, kind, accuracy) {
    `HIWIN linear ball spline ${code}; ${kind}, solid shaft, accuracy ${accuracy}. ` +
    "Nominal shaft and nut envelopes; ball tracks, bore detail, nut placement and shaft ends (appearance, approximate). " +
    "Lubrication holes, seals, balls and chamfers omitted. Source S1 p.5, p.25."
}
fn resolve(f) {
    if f.raw != () { shape(); }
    if !f.solid { return refuse("invalid", "Hollow shaft bore dimensions are not published; select the solid shaft suffix -S"); }
    let size = parse_int(f.size);
    let count = if f.count == () { 1 } else { parse_int(f.count) };
    if f.size != size.to_string() || (f.count != () && f.count != count.to_string()) {
        return refuse("invalid", "Size and nut count must not have leading zeros");
    }
    let row = table("nuts", size.to_string());
    if row == () { return refuse("invalid", "Catalogue sizes are 13, 16, 20, 25 and 32"); }
    if count < 1 || count > 4 { return refuse("invalid", "This generator supports one to four nuts (implementation limit)"); }
    let groove = parse_int(f.groove);
    let length = parse_int(f.length);
    if groove <= 0 || groove > length { return refuse("invalid", "Straight groove length must be positive and no greater than total shaft length"); }
    if groove < count * row.L { return refuse("invalid", "Straight groove region must fit the selected nuts without overlap"); }
    let n = if f.count == () { "" } else { f.count };
    let code = "SP-" + f.size + "-" + n + f.kind + "-" + f.groove + "-" + f.length + "-" + f.accuracy + "-S";
    #{ configuration: f.kind + "-" + size + "-" + count + "-" + f.accuracy,
       parameters: #{shaft_length: `${length} mm`, groove_length: `${groove} mm`},
       properties: #{part_number: code, description: description(code, f.kind, f.accuracy), material: "Unspecified", surface: "",
                     size: size, count: count, kind: f.kind, groove: groove, length: length, accuracy: f.accuracy} }
}
fn fields(configuration, parameters) {
    let p = configuration.split("-");
    #{kind: p[0], size: p[1], count: p[2], groove: parameters.groove_length.split(" ")[0],
      length: parameters.shaft_length.split(" ")[0], accuracy: p[3], solid: true}
}
