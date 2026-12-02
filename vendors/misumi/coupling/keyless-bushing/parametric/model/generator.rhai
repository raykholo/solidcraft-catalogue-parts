// Table-driven ordering rules; geometry is in the single configured family model.
fn g(n) { if n == n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn invalid() { refuse("invalid", "No published size or invalid ordering grammar") }
fn numeric(s) {
 if s == "" { return false; }
 let dots = 0;
 for i in 0..s.len() {
  let ch=s.sub_string(i,1);
  if ch=="." { dots+=1; if i==0 || i==s.len()-1 { return false; } }
  else if !"0123456789".contains(ch) { return false; }
 }
 dots<=1
}
fn resolve(f) {
 let c=if f.contains("raw") { f.raw.to_upper() } else { code(f) };
 if c.contains("-LK") || c.contains("-RK") { return refuse("not_modelled", "Unsupported option: keyway alterations are not modelled"); }
 let parts=c.split("-");
 if parts.len()<2 { return invalid(); }
 let prefix=parts[0]+"-"+parts[1];
 let row=table("sizes",prefix);
 if row==() { return invalid(); }
 let key=c;
 if row.keyless==0 {
  if parts.len()!=4 || !numeric(parts[2]) || !numeric(parts[3]) {
   return refuse("invalid", "Invalid ordering grammar or unsupported option; expected type/size-d1-d2");
  }
  let a=parse_float(parts[2]); let b=parse_float(parts[3]);
  if a>b { return refuse("invalid", "Catalogue requires d1 <= d2"); }
  let bs=row.bores.to_string().split(" ");
  let left=false;let right=false;
  for s in bs { let n=parse_float(s);if n==a {left=true;}if n==b {right=true;} }
  if !left || !right { return refuse("invalid", "Bore combination is not published for this size"); }
  key=prefix+"-"+g(a)+"-"+g(b);
 } else if parts.len()!=2 { return invalid(); }
 let r=table("codes",key);
 if r==() { return invalid(); }
 #{configuration:key, parameters:#{},properties:#{part_number:c,description:r.description.replace(key,c),material:r.material}}
}
fn code(f) {
 if f.contains("raw") { return f.raw.to_upper(); }
 let c=f.kind+g(f.size.to_float());
 if f.contains("length") { c+="L"+g(f.length.to_float()); }
 if f.contains("left") { c+="-"+g(f.left.to_float())+"-"+g(f.right.to_float()); }
 c
}

fn fields(configuration, parameters) {
 let parts=configuration.split("-");
 let prefix=parts[0]+"-"+parts[1];
 let s=table("sizes",prefix);let r=table("codes",configuration);
 #{raw:configuration,kind:s.type,size:if s.keyless==1 { s.d } else { s.D },length:s.L,left:r.left,right:r.right}
}
