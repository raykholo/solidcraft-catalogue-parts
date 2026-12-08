fn resolve(f) {
 let c=f.raw;
 let r=table("codes",c);
 if r==() {
  let e=table("refusals",c);
  if e!=() { return refuse("invalid",e.message); }
  return refuse("invalid","Designation is absent from catalogue standard combinations");
 }
 #{configuration:c, parameters:#{length:r.length, thread_length:r.thread_length}, properties:#{part_number:c,description:r.description}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
