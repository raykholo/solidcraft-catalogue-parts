// Catalogue-only resolver for the MISUMI Economy stepped and grooved linear shafts; independent of the Python parser.
fn fail(s) { return refuse("invalid", s) }
fn g(v) { let f = v.to_float(); if f == f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn rule(k) { table("rules", k, "value").to_float() }
fn digits(s) {
 if s.len() == 0 { return false; }
 for i in 0..s.len() { if !"0123456789".contains(s.sub_string(i, 1)) { return false; } }
 true
}
fn numeric(s) {
 let a = s.split(".");
 if a.len() > 2 { return false; }
 for part in a { if !digits(part) { return false; } }
 true
}
fn letters(s) {
 let i = 0;
 while i < s.len() && "ABCDEFGHIJKLMNOPQRSTUVWXYZ".contains(s.sub_string(i, 1)) { i += 1; }
 s.sub_string(0, i)
}
fn order(form) {
 if form == "H" { return ["F", "P", "M", "T"]; }
 if form == "J" { return ["F", "P", "T"]; }
 if form == "G" { return ["F", "P", "M"]; }
 if form == "C" { return ["F", "P"]; }
 if form == "A" { return ["F", "P", "M", "N"]; }
 if form == "NA" { return ["F", "P", "N"]; }
 []
}
fn whole(name, v) { if v != v.floor() { name + " must be given in 1 mm increments" } else { "" } }
fn thread_choice(name, v, list, D) {
 let found = false;
 let shown = "";
 for c in list.split("|") {
  if parse_float(c) == v { found = true; }
  if shown != "" { shown += ", "; }
  shown += c;
 }
 if found { return ""; }
 let msg = name + g(v) + " is not in the D=" + g(D);
 msg += " thread selection " + shown;
 msg
}
fn resolve(fields) {
 let code = fields.raw;
 code.trim();
 code = code.to_upper();
 let parts = code.split("-");
 let expected = "expected E-<type><D>-<L> followed by the catalogue values";
 if parts.len() < 3 || parts[0] != "E" { return fail(expected); }
 let name = letters(parts[1]);
 let size_text = parts[1].sub_string(name.len());
 if name == "" || !numeric(size_text) { return fail(expected); }
 let typ = "E-" + name;
 let D = parse_float(size_text);
 if table("types", typ) == () { return fail("type is not in this family's catalogue table"); }
 let kind = table("types", typ);
 let form = kind.form;
 let key = if form == "R" { g(D) } else { form + ":" + g(D) };
 if table("sizes", key) == () { return fail("D=" + g(D) + " is not in the " + typ + " catalogue table"); }
 let size = table("sizes", key);
 if size.modelled != 1 { return fail("D=" + g(D) + " row of " + typ + " is not listed on the catalogue page; not modelled"); }
 let tol_key = kind.tolerance + ":" + g(D);
 if table("tolerances", tol_key) == () { return fail("D=" + g(D) + " is not offered with the " + kind.tolerance + " tolerance of " + typ); }
 let alterations = table("rules", "alterations", "value").split("|");
 for i in 2..parts.len() {
  let option = letters(parts[i]);
  if option in alterations { return fail("alteration not modelled: " + option); }
 }
 if !numeric(parts[2]) { return fail("expected a numeric L after E-<type><D>"); }
 let L = parse_float(parts[2]);
 let wanted = order(form);
 let usage = typ + " takes ";
 if wanted.len() == 0 { usage += "no value"; }
 for k in wanted { usage += "-" + k + "<value>"; }
 usage += " after L";
 if parts.len() - 3 != wanted.len() { return fail(usage); }
 let values = #{};
 for i in 0..wanted.len() {
  let token = parts[i + 3];
  let k = wanted[i];
  if letters(token) != k || !numeric(token.sub_string(k.len())) { return fail(usage); }
  values[k] = parse_float(token.sub_string(k.len()));
 }
 let problem = whole("L", L);
 if problem != "" { return fail(problem); }
 if L < size.Lmin || L > size.Lmax {
  let msg = "L=" + g(L) + " is outside " + g(size.Lmin);
  msg += " to " + g(size.Lmax) + " for D=" + g(D);
  return fail(msg);
 }
 let tol = table("tolerances", tol_key);
 let row = kind;
 row.upper = tol.upper;
 row.lower = tol.lower;
 row.ring = if form == "R" { size.ring } else { "" };
 row.groove_n = if form == "R" { size.groove_n } else { "" };
 let s = #{code: code, form: form, D: D, L: L, row: row, F: 0.0, P: 0.0, T: 0.0, M: 0.0, N: 0.0, segments: [], grooves: [], taps: []};
 if form == "R" {
  let n = size.groove_n;
  let w = size.groove_m;
  let d = size.groove_d;
  s.segments = [[0, L, D]];
  s.grooves = [[n - w, w, d, "Left groove"], [L - n, w, d, "Right groove"]];
  return finish(s);
 }
 let P = values.P;
 problem = whole("P", P);
 if problem != "" { return fail(problem); }
 if P < size.Pmin || P > size.Pmax {
  let msg = "P=" + g(P) + " is outside the D=" + g(D);
  msg += " selection " + g(size.Pmin) + " to " + g(size.Pmax);
  return fail(msg);
 }
 for k in ["F", "T"] {
  if !(k in values) { continue; }
  let v = values[k];
  problem = whole(k, v);
  if problem != "" { return fail(problem); }
  let high = rule("step_ratio") * P;
  if v < rule("step_min") || v > high {
   let lowest = g(rule("step_min"));
   let msg = k + "=" + g(v);
   msg += " is outside " + lowest;
   msg += " to 4xP=" + g(high);
   return fail(msg);
  }
 }
 let F = values.F;
 let T = if "T" in values { values.T } else { 0.0 };
 for k in ["M", "N"] {
  if k in values {
   problem = thread_choice(k, values[k], size[k].to_string(), D);
   if problem != "" { return fail(problem); }
  }
 }
 let M = if "M" in values { values.M } else { 0.0 };
 let N = if "N" in values { values.N } else { 0.0 };
 let m_need = M + rule("m_p_clearance");
 if M > 0.0 && m_need > P {
  let msg = "M+3=" + g(m_need);
  msg += " exceeds P=" + g(P);
  return fail(msg);
 }
 let Y = F + L + T;
 if Y > size.Ymax {
  let msg = "overall Y=" + g(Y);
  msg += " exceeds the catalogue maximum " + g(size.Ymax);
  msg += " for D=" + g(D);
  return fail(msg);
 }
 let n_need = N * rule("n_l_ratio");
 if form == "NA" && n_need > L {
  let msg = "Nx3=" + g(n_need);
  msg += " exceeds L=" + g(L);
  return fail(msg);
 }
 s.F = F;
 s.P = P;
 s.T = T;
 s.M = M;
 s.N = N;
 s.segments = [[-F, F, P], [0, L, D]];
 if form == "H" || form == "J" { s.segments.push([L, T, P]); }
 let factor = rule("tap_factor");
 let taps = [];
 if M > 0.0 { taps.push([-F, M, factor * M, "Left tap", 1]); }
 if form == "H" {
  taps.push([L + T, M, factor * M, "Right tap", 1]);
  if 2.0 * factor * M >= Y {
   let msg = "tap depths Mx2 from both ends meet within Y=" + g(Y);
   msg += "; that depth is not published";
   return fail(msg);
  }
 }
 if form == "G" && factor * M >= Y {
  let msg = "tap depth Mx2=" + g(factor * M);
  msg += " reaches the far end of Y=" + g(Y);
  msg += "; that depth is not published";
  return fail(msg);
 }
 if N > 0.0 { taps.push([L, N, factor * N, "Right tap", 1]); }
 if form == "A" && factor * (M + N) >= Y {
  let big = if M >= N { M } else { N };
  let small = if M >= N { N } else { M };
  let need = rule("overlap_big") * big + rule("overlap_add") + small;
  if Y < need {
   let msg = "tap depths overlap: Y=" + g(Y);
   msg += " is below the required " + g(need);
   return fail(msg);
  }
  let index = if N <= M { 1 } else { 0 };
  let limit = Y - factor * big - 1.0;
  if limit < taps[index][2] { taps[index][2] = limit; }
  taps[index][4] = 0;
 }
 s.taps = taps;
 finish(s)
}
fn finish(s) {
 let p = geometry_parameters(s);
 let properties = #{part_number: s.code, material: s.row.material, description: description(s), shape: s};
 #{configuration: "base", parameters: p, properties: properties}
}
fn mm(v) { g(v) + " mm" }
fn geometry_parameters(s) {
 let p = #{raw: "'" + s.code + "'", d_main: mm(s.D), len_l: mm(s.L)};
 if s.form == "R" {
  p.groove_n = mm(s.grooves[0][0]);
  p.groove_w = mm(s.grooves[0][1]);
  p.groove_d = mm(s.grooves[0][2]);
  return p;
 }
 p.d_step = mm(s.P);
 p.len_f = mm(s.F);
 let right = s.form == "H" || s.form == "J";
 p.t_on = if right { "1" } else { "0" };
 if right { p.len_t = mm(s.T); }
 p.tl_on = "0";
 p.tr_on = "0";
 for t in s.taps {
  let side = if t[3] == "Left tap" { "tl" } else { "tr" };
  p[side + "_on"] = "1";
  p[side + "_m"] = mm(t[1]);
  p[side + "_depth"] = mm(t[2]);
 }
 p
}
fn fields(configuration, p) { #{raw: p.raw.sub_string(1, p.raw.len() - 2)} }
fn no_match(raw) { return fail("expected E-<type><D>-<L> followed by the catalogue values") }
fn fmt3(x) {
 let v = (x.to_float().abs() * 1000.0).round().to_int().to_string();
 while v.len() < 4 { v = "0" + v; }
 let sign = if x < 0 { "-" } else { "+" };
 let ints = v.sub_string(0, v.len() - 3);
 let frac = v.sub_string(v.len() - 3, 3);
 sign + ints + "." + frac
}
fn description(s) {
 let r = s.row;
 let text = "MISUMI Economy linear shaft " + s.code + "; " + r.material;
 text += "; hardness: " + r.hardness + "; surface: " + r.surface;
 text += "; D " + r.tolerance + " " + fmt3(r.upper) + "/" + fmt3(r.lower) + " mm";
 if s.form == "R" { text += "; grooves for " + r.ring + ", rings not included"; } else { text += "; step diameter P g7"; }
 text
}
