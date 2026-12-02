// Independent table resolver. The derived tables are generated from data/*.csv.
fn error() { refuse("invalid", "Unsupported timing pulley selection; use the catalogue tooth count, belt width, shape and bore options."); }
fn g(x) {
    let v = x.to_float();
    if v == v.floor() { v.to_int().to_string() } else { v.to_string() }
}
fn lookup(tab, key, column) {
    let v = table(tab, key, column);
    if v == () { error(); }
    v
}
fn description(code, n, pd, od, ds, material, surface) {
    let text = "MISUMI Economy timing pulley " + code + "; " + n + " teeth; ";
    text += "pitch diameter " + pd + " mm; outside diameter " + od + " mm; ";
    text += "bore " + ds + " mm H7; " + material + "; " + surface + ". ";
    text += "Nominal catalogue dimensions. Rolled tooth flank, flange slope, tap depth and keyless taper (appearance, approximate).";
    text
}
fn resolve(fields) {
    if fields.contains("raw") { error(); }
    let typ = "E-" + fields.type.to_string().to_upper();
    let profile = fields.profile.to_string().to_upper();
    let shape = fields.shape.to_string().to_upper();
    let spec = if fields.contains("spec") { fields.spec.to_string().to_upper() } else { "" };
    let width = fields.width.to_string();
    let ds = fields.d.to_string();
    let d = 0.0;
    try { d = parse_float(ds); } catch (err) { error(); }
    if ds != g(d) { error(); }
    let n = parse_int(fields.teeth.to_string());
    if fields.teeth.to_string() != g(n) { error(); }
    let key_type = typ + "/" + profile;
    let family = lookup("types", key_type, "family");
    let key = family + "/" + profile + "/" + width + "/" + shape + "/" + n;
    let aw = width;
    if family == "standard" {
        let ew = lookup("columns", "exception_"+profile, "value").to_string();
        if !(spec == "P" && shape == "A" && ew == "W"+width) { aw = "-"; }
    }
    let ak = family + "/" + profile + "/" + aw + "/" + shape + "/" + n + "/" + spec;
    let allowed = lookup("availability", ak, "allowed").to_string().split("|");
    if !allowed.contains(ds) { error(); }
    let code = typ + n + profile + width + "-" + shape + "-" + spec + ds;
    let special = lookup("availability", ak, "exceptional").to_string().split("|");
    if special.contains(ds) && !lookup("special", "codes", "codes").to_string().split("|").contains(code) { error(); }
    let state = family + "/" + profile + "/" + width + "/" + shape + "/" + spec + "/" + ds;
    if family == "standard" { state = family + "/" + profile + "/" + spec + "/" + ds; }
    state += "/" + g(lookup("geometry", key, "no_n_taps"));
    let params = #{};
    // The column lists are generated alongside the tables, not copied dimensions.
    let columns = lookup("columns", "geometry", "value").to_string().split("|");
    let state_columns = lookup("columns", "state", "value").to_string().split("|");
    let unitless = lookup("columns", "unitless", "value").to_string().split("|");
    for name in columns {
        let value = if state_columns.contains(name) { lookup("bores", state, name) } else { lookup("geometry", key, name) };
        params[name] = g(value) + if unitless.contains(name) { "" } else { " mm" };
    }
    // Standard round bores remain driven by the user parameter on rebuild.
    if family == "standard" { params.mount = "bore"; }
    if lookup("geometry", key, "hubbed") == 0 { params.hub_d = g(d) + " mm"; }
    params.ordering_type = fields.type.to_string().to_upper();
    params.ordering_profile = profile;
    params.ordering_width = width;
    params.ordering_shape = shape;
    params.ordering_spec = spec;
    let pd = g(lookup("geometry", key, "pd"));
    let od = g(lookup("geometry", key, "od"));
    let material = lookup("types", key_type, "material");
    let surface = lookup("types", key_type, "surface");
    let desc = description(code, n, pd, od, ds, material, surface);
    #{configuration: "Catalogue", parameters: params,
      properties: #{part_number: code, description: desc, material: material + "; " + surface,
                    type_name: typ, profile: profile, width: width, shape: shape, spec: spec,
                    teeth: n, family: family, base_material: material, surface: surface}}
}
fn fields(configuration, parameters) {
    #{type: parameters.ordering_type, profile: parameters.ordering_profile,
      width: parameters.ordering_width, shape: parameters.ordering_shape,
      spec: parameters.ordering_spec,
      teeth: parameters.teeth.split(" ")[0],
      d: g(parse_float(parameters.bore.split(" ")[0]))}
}
