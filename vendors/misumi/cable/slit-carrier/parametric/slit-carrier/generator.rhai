// Catalogue-only resolution; tables preserve source ids and printed pages.
fn no_match(raw) { "Expected catalogue carrier ordering code" }
fn digits(s) {
    if s.len() == 0 { return false; }
    for c in s.chars() { if c < '0' || c > '9' { return false; } }
    true
}
fn resolve(fields) {
    let code = fields.raw.to_upper(); let a = code.split("-");
    if a.len() < 5 { return refuse("invalid", "Expected type-height-width-radius-links"); }
    let key = a[0]+"-"+a[1]+"-"+a[2]+"-"+a[3];
    let r = table("links", key);
    if r == () { return refuse("invalid", "Unsupported catalogue type, inner size or bend radius"); }
    if !digits(a[4]) { return refuse("invalid", "Link count must be an integer"); }
    let n = parse_int(a[4]);
    if n < r.min_links || n > r.max_links { return refuse("invalid", "Number of links outside catalogue range"); }
    let seen = []; let i = 5; let seps = 0; let combs = 0;
    while i < a.len() {
        if i+1 >= a.len() { return refuse("invalid", "Incomplete accessory option"); }
        let tag = a[i];
        if !digits(a[i+1]) { return refuse("invalid", "Accessory quantity must be an integer"); }
        let q = parse_int(a[i+1]);
        if tag in seen { return refuse("invalid", "Repeated accessory option"); }
        seen.push(tag);
        if tag == "S"+r.A.to_string() {
            if r.separator != 1 { return refuse("invalid", "Separators unavailable or quantity outside 4..65"); }
            let accessory = table("accessories", tag);
            if accessory == () { return refuse("invalid", "Separators unavailable or quantity outside 4..65"); }
            if q < accessory.min_quantity || q > accessory.max_quantity { return refuse("invalid", "Separators unavailable or quantity outside 4..65"); }
            seps = q;
        } else if tag == "Z"+r.A.to_string() {
            if r.type != "E-MXA" { return refuse("invalid", "Connector comb plates unavailable or quantity outside 2..10"); }
            let accessory = table("accessories", tag);
            if accessory == () { return refuse("invalid", "Connector comb plates unavailable or quantity outside 2..10"); }
            if q < accessory.min_quantity || q > accessory.max_quantity { return refuse("invalid", "Connector comb plates unavailable or quantity outside 2..10"); }
            combs = q;
        } else { return refuse("invalid", "Unsupported accessory option"); }
        i += 2;
    }
    let material=if r.type.starts_with("C-MS") { "PA" } else { "PA+Glass Fiber" };
    #{configuration: key, parameters: #{length: n*r.P, separators: seps, combs: combs}, properties: #{part_number: code, description: "MISUMI cable carrier, straight catalogue envelope", material: material, surface: ""}}
}
fn fields(configuration, parameters) {
    let r = table("links", configuration);
    let code = configuration+"-"+(parameters.length/r.P).ceil().to_int().to_string();
    if parameters.combs > 0 { code += "-Z"+r.A.to_string()+"-"+parameters.combs.to_int().to_string(); }
    if parameters.separators > 0 { code += "-S"+r.A.to_string()+"-"+parameters.separators.to_int().to_string(); }
    #{raw: code}
}
