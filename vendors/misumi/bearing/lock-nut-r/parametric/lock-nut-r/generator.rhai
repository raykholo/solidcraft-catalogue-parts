// Catalogue table lookup; all refusals are returned to the caller.
fn g(v) { let n=v.to_float(); if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn decimal(s) {
 if s.len()==0 { return false; } let dots=0; let digits=0;
 for i in 0..s.len() { let c=s.sub_string(i,1); if c=="." { dots+=1; } else if "0123456789".contains(c) { digits+=1; } else { return false; } }
 dots<=1 && digits>0 && !s.starts_with(".") && !s.ends_with(".")
}
fn resolve(fields) {
 let spacer=false; let key=""; let raw=""; let length=0.0;
 if "raw" in fields {
  raw=fields.raw.to_upper(); key=raw;
  if spacer {
   let b=raw.split("-");
   if b.len()!=4 || !decimal(b[3]) { return refuse("invalid","Unsupported ordering code or option"); }
   key=b[0]+"-"+b[1]+"-"+b[2];length=parse_float(b[3]);
  }
 } else if spacer { key=fields.type+g(fields.bore)+"-"+g(fields.outside);length=fields.length.to_float();raw=key+"-"+g(length); }
 else { key=fields.type+g(fields.size);raw=key; }
 let row=table("sizes",key);
 if row==() { return refuse("invalid","Unsupported ordering code or option"); }
 let parameters=#{};
 if spacer {
  if length<row.Lmin || length>row.Lmax || (length/row.Lstep-(length/row.Lstep).round()).abs()>0.0000001 { return refuse("invalid","Length must be in the catalogue range in 0.1 mm increments"); }
  raw=key+"-"+g(length);parameters.L=g(length)+" mm";
 }
 #{configuration:key,parameters:parameters,properties:#{part_number:raw,description:raw+row.description_tail,material:row.material+"; "+row.surface}}
}
fn fields(configuration,parameters) {
 let row=table("sizes",configuration);
 if row==() { return refuse("invalid","Unsupported ordering code or option"); }
 if false {
  let length=if "L" in parameters { parse_float(parameters.L.to_string().split(" ")[0]) } else { row.L.to_float() };
  return #{type:row.type,bore:row.d.to_int(),outside:row.D.to_int(),length:length};
 }
 #{type:row.type,size:row.size.to_int()}
}
fn no_match(raw) { "Unsupported ordering code or option" }
