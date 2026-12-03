// HIWIN CRG roller guideway: fields from the ordering-code template -> configuration row + parameter overrides.
// Plain Rhai with the registered table(name, key[, column]) and refuse(kind, message), nothing else.
// Three products, three templates: a set (rail with blocks), a rail alone (CRGR) and a block alone. A dust-protection code (+ZZ, +DD, +KK)
// replaces the block length L (Table 2-10-17): the answer carries it as the parameter L. Every refusal below is the Python generator's
// message (src/catalogue.py), in the order the Python generator checks.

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

// the first dust-protection code (ZZ, DD or KK) standing alone in the option text, "" when there is none
fn dust_code(f) {
    if !("opt" in f) { return ""; }
    let run = "";
    for ch in f.opt.to_upper().chars() {
        if (ch >= 'A' && ch <= 'Z') || (ch >= '0' && ch <= '9') {
            run += ch;
        } else {
            if run == "ZZ" || run == "DD" || run == "KK" { return run; }
            run = "";
        }
    }
    if run == "ZZ" || run == "DD" || run == "KK" { run } else { "" }
}

fn size_check(f) {
    if table("rails", f.size) == () {
        refuse("invalid", `CRG size ${f.size}: catalogue sizes are 15, 20, 25, 30, 35, 45, 55, 65`);
    }
}

fn rail_mount_check(rm) {
    if rm == "T" {
        refuse("not_modelled", "CRGR rail mounted from the bottom (T) is unsupported: the CRG model number lists top mounting R only; no tapped-hole dimensions for it (the rail columns on p.183-185 are the top-mounted R rail), so it is not drawn");
    }
}

fn rail_checks(f) {
    size_check(f);
    let lim = param("max_len");
    if f.length > lim.to_float() {
        refuse("invalid", `rail length ${g(f.length)} mm above the maximum ${g(lim)} mm (Table 2-10-1)`);
    }
    let lo = param("min_len");
    if f.length < lo.to_float() {
        refuse("invalid", `rail length ${g(f.length)} mm below the catalogue minimum ${g(lo)} mm (Table 2-10-1)`);
    }
}

fn precision_check(f, allowed, what) {
    if "prec" in f && !allowed.contains(f.prec) {
        let list = "";
        for v in allowed {
            if list != "" { list += ", "; }
            list += v;
        }
        refuse("invalid", `accuracy class ${f.prec} is not offered for ${what}: the CRG series has ${list} there (model number, p.173)`);
    }
}

// L = (n-1)P + 2E (p.183-185): the most holes whose end distance E is the standard Es or lies within (smallest, P/2)
fn holes(length, rail) {
    let es = rail.Es.to_float();
    let p = rail.P.to_float();
    let lo = if es < p / 2.0 { es } else { p / 2.0 };
    let hi = p / 2.0;
    let n = ((length - 2.0 * lo + 0.000000001) / p).floor().to_int() + 1;
    let e = (length - (n - 1).to_float() * p) / 2.0;
    let gl = g(length);
    let e2 = two_decimals(e);
    if n < 2 || e < lo - 0.000000001 {
        refuse("invalid", `rail length ${gl} leaves end distance ${e2} mm, below the smallest end distance ${g(lo)} mm (p.183-185)`);
    }
    if (e - es).abs() > 0.000000001 && e > hi + 0.000000001 {
        let gh = g(hi);
        let ges = g(es);
        refuse("invalid", `rail length ${gl} leaves end distance ${e2} mm, above P/2 = ${gh} mm and not the standard Es = ${ges} mm (an unstable rail end, p.183-185)`);
    }
    #{ n: n, e: e }
}

// the block of the row, with the block length of a dust-protection code (Table 2-10-17)
fn block_of(f) {
    if (f.kind == "H" || f.kind == "L") && f.mount != "A" {
        refuse("invalid", `CRGH is mounted from the top only: CRGH${f.size}${f.load}A (the catalogue lists CRGH-CA / CRGH-HA)`);
    }
    if f.kind == "W" && f.mount != "C" {
        refuse("invalid", `CRGW has mounting code C (top or bottom): CRGW${f.size}${f.load}C (the catalogue lists CRGW-CC / CRGW-HC)`);
    }
    if f.kind == "L" && f.size == "65" { refuse("invalid", "CRGL65 is not in the catalogue table"); }
    let b = table("blocks", `CRG${f.kind}-${f.load}${f.mount}-${f.size}`);
    if b == () {
        refuse("invalid", `CRG${f.kind}${f.size}${f.load}${f.mount} is not in the catalogue table (no row for it: the CRG15 tables list the heavy load C block only)`);
    }
    let dust = dust_code(f);
    if dust != "" {
        b.L = table("dust", `${f.size}${f.load}`, dust);
    }
    b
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

fn dust_parameters(f, b, params) {
    if dust_code(f) != "" { params.L = `${g(b.L)} mm`; }
    params
}

fn resolve_set(f) {                                 // CRG<kind><size><load><mount>[E]<n>R<length>...
    size_check(f);
    let b = block_of(f);
    rail_mount_check(f.rm);
    rail_checks(f);
    precision_check(f, ["H", "P", "SP", "UP"], "a rail with blocks (non-interchangeable set)");
    holes(f.length, table("rails", f.size));
    if f.n < 1 {
        refuse("invalid", "a set has at least one block (the digit before R is the number of blocks per rail)");
    }
    fit_check(f, b);
    let row = `CRG${f.kind}-${f.load}${f.mount}-${f.size}`;
    let len = `${g(f.length)} mm`;
    let nb = `${f.n}`;
    let ps = dust_parameters(f, b, #{ length: len, blocks: nb });
    #{ configuration: row, parameters: ps }
}

fn resolve_block(f) {                               // a block alone
    size_check(f);
    let b = block_of(f);
    if "preload" in f && f.preload == "ZB" {
        refuse("invalid", "the interchangeable block form has preload Z0 or ZA only (model number, p.173); ZB belongs to a set (non-interchangeable)");
    }
    precision_check(f, ["H", "P"], "an interchangeable block");
    let row = `CRG${f.kind}-${f.load}${f.mount}-${f.size}-block`;
    #{ configuration: row, parameters: dust_parameters(f, b, #{}) }
}

fn resolve_rail(f) {                                // CRGR<size>R<length>...
    rail_mount_check(f.rm);
    size_check(f);
    rail_checks(f);
    precision_check(f, ["H", "P"], "a rail ordered alone (interchangeable rail)");
    holes(f.length, table("rails", f.size));
    let len = `${g(f.length)} mm`;
    #{ configuration: `CRGR-${f.size}`, parameters: #{ length: len } }
}

// what the Python generator says for a code its regular expressions do not accept: the CRG chapter prints no stainless option (M)
fn generic(f) {
    let code = "CRG";
    if "kind" in f { code += `${f.kind}${f.size}${f.load}${f.mount}`; } else { code += `R${f.size}`; }
    if "eblock" in f && f.eblock { code += "E"; }
    if "n" in f { code += `${f.n}`; }
    if "rm" in f { code += `${f.rm}${g(f.length)}`; }
    if "erail" in f && f.erail { code += "E"; }
    if "preload" in f { code += f.preload; }
    if "prec" in f { code += f.prec; }
    code += "M";
    if "rails" in f { code += f.rails; }
    if "opt" in f { code += "+" + f.opt; }
    if "raw_code" in f { shape_error(f.raw_code); }
    refuse("invalid", `'${code}': expected a set CRG<H|L|W><size><C|H><A|C><n>R<length>[Z0|ZA|ZB][H|P|SP|UP], e.g. CRGH20CA2R1000ZAH, a rail CRGR<size>R<length>, e.g. CRGR25R1240, or a block CRGW25CC`);
}

fn resolve(f) {
    if "raw" in f { shape_error(if "raw_code" in f { f.raw_code } else { f.raw }); }
    if "opt" in f {
        let count = 0;
        let seen = [];
        for token in f.opt.to_upper().split("+") {
            if !["CS", "SS", "ZZ", "DD", "KK"].contains(token) || seen.contains(token) {
                refuse("not_modelled", "unsupported dust or accessory option; use one of SS, ZZ, DD, KK and optional CS");
            }
            seen.push(token);
            if token != "CS" { count += 1; }
        }
        if count > 1 { refuse("not_modelled", "unsupported dust or accessory option; use one of SS, ZZ, DD, KK and optional CS"); }
    }
    if !("kind" in f) && "opt" in f && f.opt.to_upper() != "CS" {
        refuse("not_modelled", "rail-only codes support CS only; dust codes require a block");
    }
    if ("eblock" in f && f.eblock) || ("erail" in f && f.erail) {
        refuse("not_modelled", "special E blocks and rails require dimensions not supplied by this generator");
    }

    if "raw" in f { shape_error(if "raw_code" in f { f.raw_code } else { f.raw }); }
    if "mat" in f { generic(f); }
    if "n" in f { resolve_set(f) } else if "kind" in f { resolve_block(f) } else { resolve_rail(f) }
}

fn describe(f) {
    let rail = table("rails", f.size);
    if "kind" in f && !("length" in f) { return `CRG${f.kind}${f.size}${f.load}${f.mount} block`; }
    let h = holes(f.length, rail);
    let blocks = if "n" in f { `; ${f.n} CRG${f.kind}${f.size}${f.load}${f.mount} block(s)` } else { "" };
    `CRGR${f.size} rail of ${g(f.length)} mm: ${h.n} holes at pitch ${g(rail.P)} mm, end distance ${g(h.e)} mm${blocks}`
}

fn shape_error(code) {
    refuse("invalid", `'${code}': expected a set CRG<H|L|W><size><C|H><A|C><n>R<length>[Z0|ZA|ZB][H|P|SP|UP], e.g. CRGH20CA2R1000ZAH, a rail CRGR<size>R<length>, e.g. CRGR25R1240, or a block CRGW25CC`);
}
