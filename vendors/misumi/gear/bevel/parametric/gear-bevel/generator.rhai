// Finite catalogue selections, with a canonical key distinct from typed metadata.
fn g(x) {let f=x.to_float();if f==f.floor() {f.to_int().to_string()} else {f.to_string()}}
fn digits(s) {if s=="" {return false;} for ch in s.chars() {if !"0123456789".contains(ch) {return false;}} true}
fn key(code) {
 let a=code.split("-");if a.len()<4 || a.len()>5 || a[0]!="E" {return code;}
 let head=a[1];let cut=0;for i in 0..head.len() {if "0123456789".contains(head.sub_string(i,1)) {cut=i;break;}}
 if cut==0 || !digits(a[2]) || a[2].len()!=4 || !digits(a[3]) {return code;}
 let mt=head.sub_string(cut);let parts=mt.split(".");
 if parts.len()!=2 || !digits(parts[0]) || !digits(parts[1]) {return code;}
 let m=parse_float(mt);let ms=g(m)+(if m.to_float()==m.to_float().floor() {".0"} else {""});
 // Built in steps: one long + chain nests past the in-function expression depth limit.
 let out="E-"+head.sub_string(0,cut); out+=ms; out+="-"+a[2]; out+="-"+g(parse_int(a[3]));
 if a.len()==5 {out+="-"+a[4];} out
}
fn resolve(fields) {
 let code = fields.raw; code.trim(); code = code.to_upper();let canonical=key(code);let r=table("codes",canonical);
 if r==() {
  let e=table("refusals",code);
  if e!=() {refuse("invalid",e.message);}
  refuse("invalid","Expected a listed catalogue bevel type, module, nominal model, bore and optional spiral direction; keyways are unsupported");
 }
 let desc=`MISUMI bevel gear ${code}; nominal bore PH8; cone and tooth surface (appearance, approximate)`;
 #{configuration:canonical,parameters:#{},properties:#{part_number:code,description:desc,material:r.material,surface:""},support:#{row:r.row,bore:r.bore,tapped:r.tapped==1}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
