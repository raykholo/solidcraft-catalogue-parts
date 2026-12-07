fn resolve(fields) {
 let code=fields.raw.to_upper();
 let bits=code.split("-L");
 if bits.len()!=2 { return refuse("invalid","Select a published idler code with L"); }
 let key=bits[0]; let keys=["E-ROFAN15-5", "E-ROFAC15-5", "E-ROFAN15-6", "E-ROFAC15-6", "E-ROFAN20-6", "E-ROFAC20-6", "E-ROFAN20-8", "E-ROFAC20-8", "E-ROFAN25-6", "E-ROFAC25-6", "E-ROFAF25-6", "E-ROFAN25-8", "E-ROFAC25-8", "E-ROFAN30-8", "E-ROFAC30-8", "E-ROFAM30-8", "E-ROFAF30-8", "E-ROFAN30-10", "E-ROFAC30-10", "E-ROFAM30-10", "E-ROFAN30-12", "E-ROFAC30-12", "E-ROFAM30-12", "E-ROFAN35-10", "E-ROFAC35-10", "E-ROFAM35-10", "E-ROFAF35-10", "E-ROFAN35-12", "E-ROFAC35-12", "E-ROFAM35-12", "E-ROFAF35-12", "E-ROFAN35-15", "E-ROFAC35-15", "E-ROFAM35-15", "E-ROFAN40-8", "E-ROFAC40-8", "E-ROFAM40-8", "E-ROFAF40-8", "E-ROFAN40-10", "E-ROFAC40-10", "E-ROFAM40-10", "E-ROFAF40-10", "E-ROFAN40-12", "E-ROFAC40-12", "E-ROFAM40-12", "E-ROFAF40-12", "E-ROFAN40-15", "E-ROFAC40-15", "E-ROFAM40-15", "E-ROFAF40-15", "E-ROFAN40-20", "E-ROFAC40-20", "E-ROFAM40-20", "E-ROFAN50-10", "E-ROFAC50-10", "E-ROFAM50-10", "E-ROFAF50-10", "E-ROFAN50-12", "E-ROFAC50-12", "E-ROFAM50-12", "E-ROFAF50-12", "E-ROFAN50-15", "E-ROFAC50-15", "E-ROFAM50-15", "E-ROFAF50-15", "E-ROFAN50-20", "E-ROFAC50-20", "E-ROFAM50-20", "E-ROFAF50-20", "E-ROFAN50-25", "E-ROFAC50-25", "E-ROFAM50-25", "E-ROFAN60-12", "E-ROFAC60-12", "E-ROFAM60-12", "E-ROFAF60-12", "E-ROFAN60-15", "E-ROFAC60-15", "E-ROFAM60-15", "E-ROFAF60-15", "E-ROFAN60-20", "E-ROFAC60-20", "E-ROFAM60-20", "E-ROFAF60-20", "E-ROFAN60-25", "E-ROFAC60-25", "E-ROFAM60-25", "E-ROFAF60-25", "E-ROFAN60-30", "E-ROFAC60-30", "E-ROFAM60-30", "E-ROFAF60-30", "E-ROFAN80-25", "E-ROFAC80-25", "E-ROFAM80-25", "E-ROFAF80-25", "E-ROFAN80-30", "E-ROFAC80-30", "E-ROFAM80-30", "E-ROFAF80-30", "E-ROFAN80-35", "E-ROFAC80-35", "E-ROFAM80-35", "E-ROFAF80-35"];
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
