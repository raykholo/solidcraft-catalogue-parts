// HIWIN WE guideway: fields from the ordering-code template -> configuration row + parameter overrides.
// Plain Rhai with the registered table(name, key[, column]) and refuse(kind, message), nothing else.
// Three products, three templates: a set (rail with blocks), a rail alone (WER) and a block alone. The rail is mounted from the top (R,
// counterbored) or from the bottom (T, tapped): that is part of the configuration row's name. Every refusal below is the Python
// generator's message (src/catalogue.py), in the order the Python generator checks.

fn g(x) {                         // Python's {:g} for the values these messages carry
    let f = x.to_float();
    if f == f.floor() && f.abs() < 1000000000.0 { f.to_int().to_string() } else { f.to_string() }
}

fn two_decimals(x) {              // Python's {:.2f}
    let s = ((x * 100.0).round() / 100.0).to_string();
    let dot = s.index_of(".");
    if dot < 0 { s + ".00" } else if s.len() - dot == 2 { s + "0" } else { s }
}

fn param(name) { table("params", name, "value") }

fn size_check(f) {
    if table("rails", f.size) == () {
        refuse("invalid", `WE size ${f.size}: catalogue sizes are 17, 21, 27, 35, 50`);
    }
}

// stainless steel (M): WE15C, WE20C, WE25C. `load` is () for a rail alone.
fn stainless_check(f, load) {
    if !("mat" in f) { return false; }
    refuse("not_modelled", "WE catalogue does not specify stainless material option M");
}

fn rail_checks(f, stainless) {
    size_check(f);
    let lim = param("max_len");
    if f.length > lim.to_float() {
        let why = "";
        refuse("invalid", `rail length ${g(f.length)} mm above the maximum ${g(lim)} mm${why}`);
    }
    let r = table("rails", f.size);
    let two_es = 2.0 * r.Es.to_float();
    if f.length < param("min_len").to_float() { refuse("invalid", "WE rail minimum length is 100 mm (p.63)"); }
    if f.length < two_es {
        refuse("invalid", `rail length ${g(f.length)} mm below 2 x Es = ${g(two_es)} mm`);
    }
}

// L = (n-1)P + 2E (Eq. 2.1, p.72): the most holes with Es <= E <= P/2
fn holes(length, rail) {
    let es = rail.Es.to_float();
    let p = rail.P.to_float();
    let n = ((length - 2.0 * es) / p).floor().to_int() + 1;
    let e = (length - (n - 1).to_float() * p) / 2.0;
    while e > p / 2.0 + 0.000000001 && e - p / 2.0 >= es {
        n += 1;
        e = (length - (n - 1).to_float() * p) / 2.0;
    }
    let gl = g(length);
    let e2 = two_decimals(e);
    if e < es - 0.000000001 {
        refuse("invalid", `rail length ${gl} leaves end distance ${e2} mm, below the standard ${g(es)} mm`);
    }
    if e > p / 2.0 + 0.000000001 {
        let half = g(p / 2.0);
        refuse("invalid", `rail length ${gl} leaves end distance ${e2} mm, above P/2 = ${half} mm (unstable rail end, p.72)`);
    }
    #{ n: n, e: e }
}

// the block of the row
fn block_of(f) {
    if f.load != "C" || (f.kind == "H" && f.mount != "A") || (f.kind == "W" && f.mount != "C") || f.kind == "L" { refuse("invalid", "WE tables list WEH-CA and WEW-CC only"); }
    let b = table("blocks", `WE${f.kind}-${f.load}${f.mount}-${f.size}`);
    b
}

// what the Python generator says for a block code its regular expression does not accept (preload ZB, accuracy SP / UP on a block alone)
fn block_generic(f) {
    let code = `WE${f.kind}${f.size}${f.load}${f.mount}`;
    if f.eblock { code += "E"; }
    if "preload" in f { code += f.preload; }
    if "prec" in f { code += f.prec; }
    if "mat" in f { code += "M"; }
    if "opt" in f { code += "+" + f.opt; }
    if "raw_code" in f { shape_error(f.raw_code); }
    refuse("invalid", `'${code}': expected a set WE<H|W><size><C><A|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. WEH27CA2R1000ZAH, a rail WER<size>R<length>, e.g. WER27R1600, or a block WEW27CC`);
}

fn fit_check(f, b) {
    let gap = 10.0;                                 // BLOCK_GAP of the Python generator: the model's `gap` (illustration choice)
    let need = f.n.to_float() * b.L.to_float() + (f.n - 1).to_float() * gap;
    if need > f.length {
        let gl = g(f.length);
        let gb = g(b.L);
        let gg = g(gap);
        refuse("invalid", `${f.n} blocks of ${gb} mm with ${gg} mm gaps do not fit on a ${gl} mm rail`);
    }
}

fn resolve_set(f) {                                 // WE<kind><size><load><mount>[E]<n><R|T><length>...
    size_check(f);
    let b = block_of(f);
    let stainless = stainless_check(f, f.load);
    rail_checks(f, stainless);
    holes(f.length, table("rails", f.size));
    if f.n < 1 {
        refuse("invalid", "a set has at least one block (the digit before R is the number of blocks per rail)");
    }
    fit_check(f, b);
    let row = `WE${f.kind}-${f.load}${f.mount}-${f.size}-${f.rm}`;
    let len = `${g(f.length)} mm`;
    #{ configuration: row, parameters: #{ length: len, blocks: `${f.n}` } }
}

fn resolve_block(f) {                               // a block alone
    if ("preload" in f && f.preload == "ZB") || ("prec" in f && (f.prec == "SP" || f.prec == "UP")) { block_generic(f); }
    size_check(f);
    block_of(f);
    stainless_check(f, f.load);
    let row = `WE${f.kind}-${f.load}${f.mount}-${f.size}-block`;
    #{ configuration: row, parameters: #{} }
}

fn resolve_rail(f) {                                // WER<size><R|T><length>...
    let stainless = stainless_check(f, ());
    rail_checks(f, stainless);
    holes(f.length, table("rails", f.size));
    let len = `${g(f.length)} mm`;
    #{ configuration: `WER-${f.size}-${f.rm}`, parameters: #{ length: len } }
}

fn resolve(f) {
    if "raw_code" in f {
        if f.raw_code.to_upper().sub_string(2).contains("E") { refuse("not_modelled", "Special E blocks and rails require dimensions not specified in the WE tables"); }
        if f.raw_code.contains("+") { refuse("not_modelled", "Dust protection and reinforced caps are not yet modelled; use standard protection"); }
    }
    if ("eblock" in f && f.eblock) || ("erail" in f && f.erail) { refuse("not_modelled", "Special E blocks and rails require dimensions not specified in the WE tables"); }
    if "opt" in f { refuse("not_modelled", "Dust protection and reinforced caps are not yet modelled; use standard protection"); }
    if "raw" in f { shape_error(if "raw_code" in f { f.raw_code } else { f.raw }); }
    if "n" in f { resolve_set(f) } else if "kind" in f { resolve_block(f) } else { resolve_rail(f) }
}

fn describe(f) {
    let rail = table("rails", f.size);
    if "kind" in f && !("length" in f) { return `WE${f.kind}${f.size}${f.load}${f.mount} block`; }
    let h = holes(f.length, rail);
    let blocks = if "n" in f { `; ${f.n} WE${f.kind}${f.size}${f.load}${f.mount} block(s)` } else { "" };
    `WER${f.size}${f.rm} rail of ${g(f.length)} mm: ${h.n} holes at pitch ${g(rail.P)} mm, end distance ${g(h.e)} mm${blocks}`
}

fn shape_error(code) {
    refuse("invalid", `'${code}': expected a set WE<H|W><size><C><A|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. WEH27CA2R1000ZAH, a rail WER<size>R<length>, e.g. WER27R1600, or a block WEW27CC`);
}
