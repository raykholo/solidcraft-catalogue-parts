// Independent catalogue validation; tables are copied from the cited CSVs.
fn error() { return refuse("invalid", "Unsupported gear option: select a published type, module, tooth count, width, shape and bore combination"); }
fn no_match(raw) { error() }
fn g(x) { let f=x.to_float(); if f==f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn integer(s) {
 if s.len()==0 { return false; }
 for ch in s.chars() { if !"0123456789".contains(ch.to_string()) { return false; } }
 true
}
fn resolve(fields) {
 let c=fields.raw; c.trim(); c=c.to_upper(); let bits=c.split("-");
 if bits.len()!=6 || bits[0]!="E" || bits[1].len()<4 { return error(); }
 let tm=bits[1]; let m=tm.sub_string(tm.len()-3,3);
 let typ="E-"+tm.sub_string(0,tm.len()-3);
 let types=table("types",typ); if types==() { return error(); }
 if !types.modules.to_string().split("|").contains(m) { return error(); }
 if !integer(bits[2]) || !integer(bits[3]) { return error(); }
 let key=m+"-"+g(parse_int(bits[2]))+"-"+g(parse_int(bits[3]));
 let r=table("sizes",key); if r==() { return error(); }
 let sh=bits[4]; if sh.len()!=1 || !r.shapes.contains(sh) { return error(); }
 let keyed=types.kind=="key"; let tapped=types.kind=="tap" || keyed && sh!="A";
 if tapped && sh=="A" { return error(); }
 if (typ=="E-GEAHS" || typ=="E-GEAKS") && r.stainless==0 { return error(); }
 let bs=bits[5]; let n=bs.ends_with("N"); if n { bs=bs.sub_string(0,bs.len()-1); }
 if !integer(bs) && bs!="6.35" { return error(); }
 let bore=parse_float(bs);
 let valid=false;
 if keyed {
  valid=n && integer(bs) && r.key_min>0 && bore>=r.key_min && bore<=r.key_max;
  if (m=="1.0" || m=="1.5" || tapped) && bore==9 { valid=false; }
  if m=="1.0" && r.teeth<19 { valid=false; }
 } else {
  valid=!n && ((integer(bs) && bore>=r.bore_min && bore<=r.bore_max) || bore==6.35 && r.fractional==1);
 }
 if !valid { return error(); }
 let p=#{bore: `${bore} mm`,hub: if sh=="A" {"0"}else{"1"},keyed:if keyed {"1"}else{"0"},tapped:if tapped {"1"}else{"0"}};
 #{configuration:key,parameters:p,properties:#{part_number:c,type_name:typ,shape:sh,bore:bore,keyed:keyed,tapped:tapped,material:types.material,surface:types.surface,
 description:"MISUMI Economy spur gear; involute flanks derived from catalogue module, teeth and pressure angle. Root transitions, flank tessellation, keyway and edge treatment (appearance, approximate)."}}
}
fn code(configuration, fields) { fields.raw }
