fn resolve(fields) {
 let code=fields.raw.to_upper();
 let bits=code.split("-L");
 if bits.len()!=2 { return refuse("invalid","Select a published idler code with L"); }
 let key=bits[0]; let keys=["E-ROFAWC30-8", "E-ROFAWT30-8", "E-ROFAWM30-8", "E-ROFMWC30-8A", "E-ROFMWT30-8A", "E-ROFSWC30-8A", "E-ROFSWT30-8A", "E-ROFAWC30-10", "E-ROFAWT30-10", "E-ROFAWM30-10", "E-ROFMWC30-10", "E-ROFMWT30-10", "E-ROFSWC30-10", "E-ROFSWT30-10", "E-ROFAWC30-12", "E-ROFAWT30-12", "E-ROFAWM30-12", "E-ROFMWC30-12", "E-ROFMWT30-12", "E-ROFSWC30-12", "E-ROFSWT30-12", "E-ROFAWC35-10", "E-ROFAWT35-10", "E-ROFAWM35-10", "E-ROFMWC35-10", "E-ROFMWT35-10", "E-ROFSWC35-10", "E-ROFSWT35-10", "E-ROFAWC35-12", "E-ROFAWT35-12", "E-ROFAWM35-12", "E-ROFMWC35-12", "E-ROFMWT35-12", "E-ROFSWC35-12", "E-ROFSWT35-12", "E-ROFAWC35-15", "E-ROFAWT35-15", "E-ROFAWM35-15", "E-ROFMWC35-15", "E-ROFMWT35-15", "E-ROFSWC35-15", "E-ROFSWT35-15", "E-ROFAWC40-8", "E-ROFAWT40-8", "E-ROFAWM40-8", "E-ROFMWC40-8", "E-ROFMWT40-8", "E-ROFMWM40-8", "E-ROFSWC40-8", "E-ROFSWT40-8", "E-ROFSWM40-8", "E-ROFAWC40-10", "E-ROFAWT40-10", "E-ROFAWM40-10", "E-ROFMWC40-10", "E-ROFMWT40-10", "E-ROFMWM40-10", "E-ROFSWC40-10", "E-ROFSWT40-10", "E-ROFSWM40-10", "E-ROFAWC40-12", "E-ROFAWT40-12", "E-ROFAWM40-12", "E-ROFMWC40-12", "E-ROFMWT40-12", "E-ROFMWM40-12", "E-ROFSWC40-12", "E-ROFSWT40-12", "E-ROFSWM40-12", "E-ROFAWC40-15", "E-ROFAWT40-15", "E-ROFAWM40-15", "E-ROFMWC40-15", "E-ROFMWT40-15", "E-ROFMWM40-15", "E-ROFSWC40-15", "E-ROFSWT40-15", "E-ROFSWM40-15", "E-ROFAWC40-20", "E-ROFAWT40-20", "E-ROFAWM40-20", "E-ROFMWC40-20", "E-ROFMWT40-20", "E-ROFMWM40-20", "E-ROFSWC40-20", "E-ROFSWT40-20", "E-ROFSWM40-20", "E-ROFAWC50-10", "E-ROFAWT50-10", "E-ROFAWM50-10", "E-ROFMWC50-10", "E-ROFMWT50-10", "E-ROFMWM50-10", "E-ROFSWC50-10", "E-ROFSWT50-10", "E-ROFSWM50-10", "E-ROFAWC50-12", "E-ROFAWT50-12", "E-ROFAWM50-12", "E-ROFMWC50-12", "E-ROFMWT50-12", "E-ROFMWM50-12", "E-ROFSWC50-12", "E-ROFSWT50-12", "E-ROFSWM50-12", "E-ROFAWC50-15", "E-ROFAWT50-15", "E-ROFAWM50-15", "E-ROFMWC50-15", "E-ROFMWT50-15", "E-ROFMWM50-15", "E-ROFSWC50-15", "E-ROFSWT50-15", "E-ROFSWM50-15", "E-ROFAWC50-20", "E-ROFAWT50-20", "E-ROFAWM50-20", "E-ROFMWC50-20", "E-ROFMWT50-20", "E-ROFMWM50-20", "E-ROFSWC50-20", "E-ROFSWT50-20", "E-ROFSWM50-20", "E-ROFAWC50-25", "E-ROFAWT50-25", "E-ROFAWM50-25", "E-ROFMWC50-25", "E-ROFMWT50-25", "E-ROFMWM50-25", "E-ROFSWC50-25", "E-ROFSWT50-25", "E-ROFSWM50-25", "E-ROFAWC60-12", "E-ROFAWT60-12", "E-ROFAWM60-12", "E-ROFAWC60-15", "E-ROFAWT60-15", "E-ROFAWM60-15", "E-ROFAWC60-20", "E-ROFAWT60-20", "E-ROFAWM60-20", "E-ROFAWC60-25", "E-ROFAWT60-25", "E-ROFAWM60-25", "E-ROFAWC60-30", "E-ROFAWT60-30", "E-ROFAWM60-30", "E-ROFAWC80-25", "E-ROFAWT80-25", "E-ROFAWM80-25", "E-ROFAWC80-30", "E-ROFAWT80-30", "E-ROFAWM80-30", "E-ROFAWC80-35", "E-ROFAWT80-35", "E-ROFAWM80-35"];
 if !(key in keys) { return refuse("invalid","Select a published type, diameter and bore"); }
 let r=table("sizes",key); let tail=bits[1].split("-");
 let l=parse_int(tail[0]);
 if l<r.Lmin || l>r.Lmax || l<2*r.B+2 { return refuse("invalid","L must be in the catalogue range and at least 2B+2"); }
 let h=0.0; let x=7.0;let y=5.0;let z=2.0;
 if r.mode=="crown" {
  if tail.len()!=2 || !tail[1].starts_with("H") { return refuse("invalid","Crown requires H"); }
  h=parse_float(tail[1].sub_string(1));
  if h!=r.Hmin && h!=r.Hmid && h!=r.Hmax { return refuse("invalid","Select a published crown H"); }
 } else if r.mode=="groove" {
  let groove_shape=groove_shape(tail); if !groove_shape { return refuse("invalid","Groove requires X/Y/Z"); }
  x=parse_float(tail[1].sub_string(1)); y=parse_float(tail[2].sub_string(1));z=parse_float(tail[3].sub_string(1));
  if x<r.Xmin { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if x>r.Xmax { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if y<r.Ymin { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if y>r.Ymax { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if z<r.Zmin { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if z>r.Zmax { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if abs(x*10-round(x*10))>0.000001 { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if abs(y*10-round(y*10))>0.000001 { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
  if abs(z*10-round(z*10))>0.000001 { return refuse("invalid","Groove dimensions must use the catalogue ranges and 0.1 mm increments"); }
 } else if tail.len()!=1 { return refuse("invalid","Unsupported option"); }
 #{configuration:key, parameters:#{D:r.D,d:r.d,L:l,d1:r.d1,D1:r.D1,B:r.B,H:h,F:if r.F>0 {r.F}else{r.D+1},lip:if r.lip>0 {r.lip}else{2},X:x,Y:y,Z:z},properties:#{part_number:code,description:"MISUMI flat belt idler; crown interpolation, bearing internals and flange fasteners (appearance, approximate)",material:r.material},provenance:#{source:r.source,page:r.page}}
}
fn fields(configuration,parameters) {
 let r=table("sizes",configuration);
 let code=configuration+"-L"+parameters.L.to_int().to_string();
 if r.mode=="crown" {code+="-H"+parameters.H.to_string();}
 if r.mode=="groove" {code+="-X"+parameters.X.to_string()+"-Y"+parameters.Y.to_string()+"-Z"+parameters.Z.to_string();}
 #{raw:code}
}

fn groove_shape(tail) { if tail.len()!=4 {return false;} let labels=["X","Y","Z"]; for i in 1..4 { let token=tail[i]; let label=labels[i-1]; if !token.starts_with(label) {return false;} } true }
