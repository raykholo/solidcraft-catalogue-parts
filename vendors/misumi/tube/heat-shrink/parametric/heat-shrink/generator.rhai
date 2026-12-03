// All dimensions are read from the cited CSV, including recovered data outputs.
fn g(x) {
    let f = x.to_float();
    if f == f.floor() { f.to_int().to_string() } else { f.to_string() }
}
fn description(code, r) {
    if "family" in r {
        let s = "MISUMI " + code; s += "; before shrinkage ID D (" + r.D_kind + ") " + g(r.D); s += " +/-" + g(r.D_tol) + " mm, ";
        s += "wall H " + g(r.T); s += " +/-" + g(r.T_tol) + " mm; recovered ID d (" + r.d_kind + ") " + g(r.d) + " mm, ";
        s += "wall h " + g(r.t); s += " +/-" + g(r.t_tol) + " mm; packing " + g(r.packing_m) + " m/roll. ";
        return s + "Zero tolerance means unspecified. Cut length is a model input. Colour and adhesive layer (appearance, approximate).";
    }
    let s = "MISUMI " + code + ", capped thick wall 3:1; before shrinkage ";
    s += "ID D " + g(r.D); s += " +/-" + g(r.D_tol) + " mm, wall T " + g(r.T); s += " +/-" + g(r.T_tol) + " mm, ";
    s += "inner length l " + g(r.l); s += " +/-" + g(r.l_tol) + " mm, total L " + g(r.L); s += " +/-" + g(r.L_tol) + " mm; ";
    s += "recovered ID d <= " + g(r.d_max) + " mm, wall t " + g(r.t); s += " +/-" + g(r.t_tol) + " mm. ";
    s + "Cap contour (appearance, approximate): flat ended. Adhesive layer (appearance, approximate): not drawn separately."
}
fn no_match(raw) {
    refuse("invalid", "Unsupported heat-shrink code, size, colour or option; use a listed catalogue code. Cut length is a model input, not an ordering suffix.")
}
fn resolve(fields) {
    if !("size" in fields) { return no_match(fields.raw); }
    if "family" in fields {
        let code = "MTUBE-" + fields.family.to_string() + "-" + fields.size.to_string();
        let r = table("open", code);
        if r == () { return no_match(code); }
        return #{configuration: code, parameters: #{}, properties: #{part_number: code,
            description: description(code, r), material: r.material, surface: "", facts: r}};
    }
    let key = fields.size.to_string();
    let r = table("capped", key);
    if r == () { return no_match(key); }
    let code = "MTUBE-GAP-" + key;
    #{configuration: key, parameters: #{},
      properties: #{part_number: code, description: description(code, r),
                    material: "Polyolefin; hot melt adhesive", surface: "",
                    facts: r}}
}
fn describe(configuration, parameters) {
    if configuration.starts_with("MTUBE-") {
        let r = table("open", configuration);
        return #{part_number: configuration, description: description(configuration, r), material: r.material, surface: ""};
    }
    let r = table("capped", configuration);
    #{part_number: "MTUBE-GAP-" + configuration,
      description: description("MTUBE-GAP-" + configuration, r),
      material: "Polyolefin; hot melt adhesive", surface: ""}
}
