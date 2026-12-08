// Catalogue-backed resolver; all physical dimensions and limits come from tables.
fn cat(values) { let out=""; for value in values { out+=value.to_string(); } out }
fn step(v,s) { ((v/s)-(v/s).round()).abs()<0.0000001 }
fn g(v) { let n=v.to_float(); if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn no_match(raw) { return refuse("invalid", "Unsupported type, option or ordering syntax; use a catalogue code without alterations") }
fn resolve(f) {
 if !f.contains("typ") { return no_match(f.raw); }
 let t=table("types",f.typ); if t==() { return no_match(""); }
 let r=table("sizes",f.size); if r==() { return refuse("invalid","Unsupported catalogue size"); }
 let code=f.typ+f.size;
 let params=#{};
 let mat=t.material+"; SUS304 equivalent core";
 let description=cat([code,"; ",mat,"; M",g(r.M),"x",g(r.pitch),"; core axial dimension l1 ",g(r.l1)," mm; flats l2 ",g(r.l2)," mm; nominal dimensions; internal core, thread helix and stud end chamfers (appearance, approximate): not represented"]);
 let facts=#{code:code,typ:f.typ,row:r};
 #{configuration:f.typ+"-"+f.size, parameters:params, properties:#{part_number:code,description:description,material:mat,surface:"Nominal catalogue geometry",facts:facts}}
}

// Inverse mapping for code printing from a configured model.
fn fields(configuration, parameters) {
 let bits=configuration.split("-");
 let f=#{typ:bits[0]+"-"+bits[1],size:bits[2]};
 f
}
