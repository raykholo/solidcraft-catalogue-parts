// Ordering grammar and refusals mirror src/build.py. Dimensions are table-only.
fn resolve(f) {
    if f.raw != () { return refuse("invalid", "expected catalogue set code"); }
    let style = if f.style == () { "" } else { f.style.to_string() };
    let key = f.size.to_string() + style;
    let d = table("dimensions", key);
    if d == () { return refuse("invalid", "block style is not offered in this family"); }
    let opt = if f.options == () { "" } else { f.options.to_string().to_upper() };
    if opt != "" && opt != "ZF" && opt != "Z1" && opt != "Z2" {
        return refuse("invalid", "unsupported alteration: only ZF, Z1 and Z2 preload metadata are supported");
    }
    let length = parse_int(f.length.to_string());
    if length < d.min_length || length > d.max_length { return refuse("invalid", "length outside catalogue range"); }
    let tail = if opt == "" { "" } else { "-" + opt };
    let code = "E-" + f.material + "MLGW" + key + "-" + length.to_string() + tail;
    let material = "Stainless steel block; " + if f.material == "S" { "stainless steel rail" } else { "carbon steel rail, vacuum chromium plated" };
    // computed before the map: the generator profile allows 16 levels of expression nesting inside a function
    let material_code = if f.material == "S" { "1" } else { "0" };
    let preload_code = switch opt { "ZF" => "1", "Z1" => "2", "Z2" => "3", _ => "0" };
    #{configuration: key, parameters: #{length: length.to_string() + " mm", material_code: material_code, preload_code: preload_code},
      properties: #{part_number: code, description: "MISUMI Economy miniature guide; "+code+"; plain caps and channel (appearance, approximate)",
                    material: material, key: key, length: length}}
}
fn fields(configuration, parameters) {
    let style = if configuration.ends_with("S") { "S" } else if configuration.ends_with("H") { "H" } else { "" };
    let size = configuration;
    size.replace("S", ""); size.replace("H", "");
    let preload = parse_int(parameters.preload_code.to_string());
    #{material: if parse_int(parameters.material_code.to_string()) == 1 { "S" } else { "G" }, size: size,
      style: if style == "" { () } else {style}, length: parse_int(parameters.length.split(" ")[0]),
      options: if preload == 1 { "ZF" } else if preload == 2 { "Z1" } else if preload == 3 { "Z2" } else { () }}
}
