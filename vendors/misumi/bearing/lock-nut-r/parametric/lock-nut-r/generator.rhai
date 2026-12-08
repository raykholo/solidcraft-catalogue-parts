// Catalogue table lookup; all refusals are returned to the caller.
fn g(v) { let n=v.to_float(); if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn decimal(s) {
 if s.len()==0 { return false; } let dots=0; let digits=0;
 for i in 0..s.len() { let c=s.sub_string(i,1); if c=="." { dots+=1; } else if "0123456789".contains(c) { digits+=1; } else { return false; } }
 dots<=1 && digits>0 && !s.starts_with(".") && !s.ends_with(".")
}
fn spacer() { false }
fn invalid() { refuse("invalid","Unsupported ordering code or option") }
fn spacer_parts(raw) {
 let b=raw.split("-");
 if b.len()!=4 { return (); }
 if !decimal(b[3]) { return (); }
 b
}
fn build(key,raw,length) {
 let row=table("sizes",key);
 if row==() { return invalid(); }
 let parameters=#{};
 if spacer() {
  let q=length/row.Lstep;
  let bad=length<row.Lmin || length>row.Lmax;
  if (q-q.round()).abs()>0.0000001 { bad=true; }
  if bad { return refuse("invalid","Length must be in the catalogue range in 0.1 mm increments"); }
  raw=key+"-"+g(length);
  parameters.L=g(length)+" mm";
 }
 let material=row.material+"; "+row.surface;
 let properties=#{part_number:raw,description:raw+row.description_tail,material:material};
 #{configuration:key,parameters:parameters,properties:properties}
}
fn from_parts(fields) {
 if spacer() {
  let key=fields.type+g(fields.bore)+"-"+g(fields.outside);
  let length=fields.length.to_float();
  return build(key,key+"-"+g(length),length);
 }
 let key=fields.type+g(fields.size);
 build(key,key,0.0)
}
fn resolve(fields) {
 if !("raw" in fields) { return from_parts(fields); }
 let raw=fields.raw.to_upper();
 if !spacer() { return build(raw,raw,0.0); }
 let b=spacer_parts(raw);
 if b==() { return invalid(); }
 build(b[0]+"-"+b[1]+"-"+b[2],raw,parse_float(b[3]))
}
fn spacer_fields(row,parameters) {
 let length=row.L.to_float();
 if "L" in parameters { length=parse_float(parameters.L.to_string().split(" ")[0]); }
 #{type:row.type,bore:row.d.to_int(),outside:row.D.to_int(),length:length}
}
fn fields(configuration,parameters) {
 let row=table("sizes",configuration);
 if row==() { return invalid(); }
 if spacer() { return spacer_fields(row,parameters); }
 #{type:row.type,size:row.size.to_int()}
}
fn no_match(raw) { "Unsupported ordering code or option" }
