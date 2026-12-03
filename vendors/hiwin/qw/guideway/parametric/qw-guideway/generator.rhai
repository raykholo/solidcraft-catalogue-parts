// HIWIN QW guideway: fields from the ordering-code template -> configuration row + parameter overrides.
// Plain Rhai with the registered table(name, key[, column]) and refuse(kind, message), nothing else.
// Three products, three templates: a set (rail with blocks), a rail alone (QWR) and a block alone. The rail is mounted from the top (R,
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
    if table("rails", f.size) == () { refuse("invalid", "unsupported QW size"); }
}
// stainless steel (M): QW15C, QW20C, QW25C. `load` is () for a rail alone.
fn stainless_check(f, load) {
    if "mat" in f { refuse("not_modelled", "M material option is not catalogued for QW"); }
    false
}
fn rail_checks(f, stainless) {
    size_check(f);
    if f.length < param("min_len").to_float() || f.length > param("max_len").to_float() { refuse("invalid", "rail length must be 100..4000 mm"); }
}
// L = (n-1)P + 2E (Eq. 2.1, p.128): the most holes with Es <= E <= P/2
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
        refuse("invalid", `rail length ${gl} leaves end distance ${e2} mm, above P/2 = ${half} mm (unstable rail end, p.128)`);
    }
    #{ n: n, e: e }
}

// the block of the row
fn block_of(f) {
    if f.load != "C" || (f.kind == "H" && f.mount != "A") || (f.kind == "W" && f.mount != "C") {
        refuse("invalid", "only QWH-CA and QWW-CC blocks are catalogued");
    }
    table("blocks", `QW${f.kind}-${f.load}${f.mount}-${f.size}`)
}
// what the Python generator says for a block code its regular expression does not accept (preload ZB, accuracy SP / UP on a block alone)
fn block_generic(f) {
    let code = `QW${f.kind}${f.size}${f.load}${f.mount}`;
    if f.eblock { code += "E"; }
    if "preload" in f { code += f.preload; }
    if "prec" in f { code += f.prec; }
    if "mat" in f { code += "M"; }
    if "opt" in f { code += "+" + f.opt; }
    if "raw_code" in f { shape_error(f.raw_code); }
    refuse("invalid", `'${code}': expected a set QW<H|W><size><C|H><A|B|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. QWH20CA2R1000ZAH, a rail QWR<size>R<length>, e.g. QWR25R1600, or a block QWW25CC`);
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

fn resolve_set(f) {                                 // QW<kind><size><load><mount>[E]<n><R|T><length>...
    size_check(f);
    let b = block_of(f);
    let stainless = stainless_check(f, f.load);
    rail_checks(f, stainless);
    holes(f.length, table("rails", f.size));
    if f.n < 1 {
        refuse("invalid", "a set has at least one block (the digit before R is the number of blocks per rail)");
    }
    fit_check(f, b);
    let row = `QW${f.kind}-${f.load}${f.mount}-${f.size}`;
    let len = `${g(f.length)} mm`;
    #{ configuration: row, parameters: #{ length: len, blocks: `${f.n}` } }
}

fn resolve_block(f) {                               // a block alone
    if ("preload" in f && f.preload == "ZB") || ("prec" in f && (f.prec == "SP" || f.prec == "UP")) { block_generic(f); }
    size_check(f);
    block_of(f);
    stainless_check(f, f.load);
    let row = `QW${f.kind}-${f.load}${f.mount}-${f.size}-block`;
    #{ configuration: row, parameters: #{} }
}

fn resolve_rail(f) {                                // QWR<size><R|T><length>...
    if "prec" in f && (f.prec == "SP" || f.prec == "UP") {
        refuse("invalid", "interchangeable rail precision must be C, H or P (S7 p.120)");
    }
    let stainless = stainless_check(f, ());
    rail_checks(f, stainless);
    holes(f.length, table("rails", f.size));
    let len = `${g(f.length)} mm`;
    #{ configuration: `QWR-${f.size}`, parameters: #{ length: len } }
}

fn resolve(f) {
    if ("eblock" in f && f.eblock) || ("erail" in f && f.erail) || "opt" in f { refuse("not_modelled", "special E parts and dust/RC equipment are unsupported; only standard geometry is modelled"); }
    if "rm" in f && f.rm == "T" { refuse("not_modelled", "bottom-mounted rail dimensions are not published in the QW chapter"); }
    if "raw" in f { shape_error(if "raw_code" in f { f.raw_code } else { f.raw }); }
    if "n" in f { resolve_set(f) } else if "kind" in f { resolve_block(f) } else { resolve_rail(f) }
}

fn describe(f) {
    let rail = table("rails", f.size);
    if "kind" in f && !("length" in f) { return `QW${f.kind}${f.size}${f.load}${f.mount} block`; }
    let h = holes(f.length, rail);
    let blocks = if "n" in f { `; ${f.n} QW${f.kind}${f.size}${f.load}${f.mount} block(s)` } else { "" };
    `QWR${f.size}${f.rm} rail of ${g(f.length)} mm: ${h.n} holes at pitch ${g(rail.P)} mm, end distance ${g(h.e)} mm${blocks}`
}

fn shape_error(code) {
    refuse("invalid", `'${code}': expected a set QW<H|W><size><C|H><A|B|C><n>R<length>[Z0|ZA|ZB][C|H|P], e.g. QWH20CA2R1000ZAH, a rail QWR<size>R<length>, e.g. QWR25R1600, or a block QWW25CC`);
}
