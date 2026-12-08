// MISUMI Economy bearings with housings: ordering-code logic as plain Rhai (the same script in the three packages; tables/params.csv names
// the family). Every number comes from tables/*.csv, copies of ../data/*.csv, each row citing its source id and page.

fn g(x) {                         // Python's {:g}
    let f = x.to_float();
    if f == f.floor() && f.abs() < 1000000000.0 { f.to_int().to_string() } else { f.to_string() }
}
fn param(name) { table("params", name, "value").to_string() }
fn ints(s) { let o = []; for x in s.to_string().split("|") { o.push(parse_int(x)); } o }
fn pylist(a) {
    let s = "";
    for i in 0..a.len() { if i > 0 { s += ", "; } s += a[i].to_string(); }
    "[" + s + "]"
}
fn pyrepr(s) { if s.contains("'") && !s.contains("\"") { "\"" + s + "\"" } else { "'" + s + "'" } }
fn suffixes() { ["", "B", "A", "SA", "S"] }
fn suffix_index(m) { let a = suffixes(); for i in 0..a.len() { if a[i] == m { return i; } } 0 }

fn shape_error(raw) {
    let shown = pyrepr(raw);
    let shape = param("shape");
    return refuse("invalid", `${shown}: ${shape}`);
}
fn row_of(name, brg) {            // -> the size row; refuses
    let page = param("page");
    let ex = table("excluded", brg.to_string());
    if ex != () {
        let reason = ex.reason;
        return refuse("invalid", `${name}: bearing ${brg} is not modelled: ${reason} (p.${page})`);
    }
    let row = table("sizes", brg.to_string());
    if row == () {
        let stem = param("stem");
        let list = pylist(ints(param("bearings")));
        return refuse("invalid", `${name}: bearing ${brg} is not in the table of ${stem}; the sizes are ${list} (p.${page})`);
    }
    row
}
fn offered(name, what, v, brg, list) {
    if !(v in ints(list)) {
        let page = param("page");
        let l = pylist(ints(list));
        return refuse("invalid", `${name}: ${what} ${v} is not offered for bearing ${brg}; the choices are ${l} (p.${page})`);
    }
}
fn shape_text(kind) {
    if kind == "single" { "single bearing, rectangular block, bottom mounting, with retaining ring" }
    else if kind == "double" { "double bearings, bottom mounting, without retaining ring" }
    else { "single bearing, L-shape, with retaining ring" }
}
fn describe_size(kind, code, brg, h, t, row) {
    let shape = shape_text(kind);
    let d = g(row.d); let bd = g(row.D); let b = g(row.B);
    let s = `MISUMI Economy bearings with housing ${code}: ${shape}; bearing ${brg}ZZ (d ${d} x D ${bd} x B ${b} mm), `;
    let th = g(h.to_float() + row.H_offset.to_float()); let l = g(row.L); let dh = g(row.dh);
    s += `axis height h ${h} mm (+-0.02), total height H ${th} mm, width L ${l} mm, lower bore dh ${dh} mm`;
    s
}
fn describe_mount(kind, t, row) {
    let gt = g(t); let l1 = g(row.L1);
    if kind == "lshape" {
        let w = g(row.W); let fs = g(row.S); let d1 = g(row.d1); let w1 = g(row.W1);
        return `, plate thickness T ${gt} mm, depth W ${w} mm, foot thickness S ${fs} mm, 2 holes d1 ${d1} mm on L1 ${l1} mm at W1 ${w1} mm`;
    }
    let n = if kind == "double" { 4 } else { 2 };
    let m = row.M;
    let s = `, thickness T ${gt} mm, ${n} tapped holes ${m} on L1 ${l1} mm`;
    if kind == "double" { let eg = g(row.G); s += `, G ${eg} mm`; }
    s
}
fn describe_options(kind, alt, cc, na) {
    let s = "";
    if alt != "" { s += `, ${alt} chamfer C${cc} on both top edges`; }
    if na { s += if kind != "double" { ", bearings and retaining rings not assembled" } else { ", bearings not assembled" }; }
    s + ". Bearing internals are omitted and unprinted details are (appearance, approximate)."
}

// ---- resolve: fields -> the configuration row and the parameter values ---------------------------------------------
fn resolve(fields) {
    if fields.raw != () { return shape_error(fields.raw); }
    let kind = param("kind");
    let mat = if fields.mat == () { "" } else { fields.mat.to_string().to_upper() };
    let typ = param("stem") + mat;
    let brg = parse_int(fields.brg.to_string());
    let name = `${typ}${brg}ZZ`;
    let row = row_of(name, brg);
    let h = parse_int(fields.h.to_string());
    let t = 0;
    if kind == "double" {
        t = parse_int(fields.t.to_string());
        offered(name, "width T", t, brg, row.T_choices);
    } else {
        t = row.T.to_int();
    }
    offered(name, "height h", h, brg, row.h_choices);
    let alt = if fields.alt == () { "" } else { fields.alt.to_string().to_upper() };
    let na = fields.na == true;
    let cc = if alt == "KKC" { row.kkc.to_int() } else if alt == "KCC" { parse_int(param("kcc")) } else { 0 };
    let code = name + "-";
    if kind == "double" { code += `${t}-`; }
    code += `${h}`;
    if alt != "" { code += "-" + alt; }
    if na { code += "-NA"; }
    let desc = describe_size(kind, code, brg, h, t, row) + describe_mount(kind, t, row) + describe_options(kind, alt, cc, na);
    let types = table("types", typ);
    let surface = if types.surface == () { "" } else { types.surface.to_string() };
    let material = types.housing_material.to_string();
    if surface != "" { material += "; " + surface; }
    let index = suffix_index(mat);
    let nl = if na { 1 } else { 0 };
    let parameters = #{ hc: `${h} mm`, cc: `${cc}`, nl: `${nl}`, mtype: `${index}` };
    if kind == "double" { parameters.bt = `${t} mm`; }
    #{ configuration: `B${brg}`, parameters: parameters,
       properties: #{ part_number: code, description: desc, material: material, type: typ, brg: brg, h: h, t: t, alt: alt, na: na } }
}

// ---- the inverse: configuration row + parameters -> fields (for a bill of materials) -----------------------------------
fn number_of(s) { parse_int(s.to_string().split(" ")[0]) }
fn fields(configuration, parameters) {
    let out = #{ brg: configuration.sub_string(1), h: `${number_of(parameters.hc)}`, na: number_of(parameters.nl) == 1 };
    let mat = suffixes()[number_of(parameters.mtype)];
    if mat != "" { out.mat = mat; }
    let cc = number_of(parameters.cc);
    if cc != 0 { out.alt = if cc == parse_int(param("kcc")) { "KCC" } else { "KKC" }; }
    if param("kind") == "double" { out.t = `${number_of(parameters.bt)}`; }
    out
}
