// Catalogue-backed resolver; all physical dimensions and limits come from tables.
fn cat(values) { let out=""; for value in values { out+=value.to_string(); } out }
fn step(v,s) { ((v/s)-(v/s).round()).abs()<0.0000001 }
fn g(v) { let n=v.to_float(); if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn no_match(raw) { refuse("invalid", "Unsupported type, option or ordering syntax; use a catalogue code without alterations") }
fn resolve(f) {
 if !f.contains("typ") { no_match(f.raw); }
 let t=table("types",f.typ); if t==() { no_match(""); }
 let r=table("sizes",f.size); if r==() { refuse("invalid","Unsupported catalogue size"); }
 let code=f.typ+f.size;
 let params=#{};
 let P=f.bore.to_float(); let L=f.len.to_float(); let W=f.width.to_float();
 if P<r.pmin || P>r.pmax || !step(P,r.pstep) { refuse("invalid","P is outside the printed range or increment"); }
 if L<r.lmin || L>r.lmax || !step(L,r.lstep) { refuse("invalid","L is outside the printed range or increment"); }
 if L+r.T>P*(if P<=r.ratio_break {r.ratio_small} else {r.ratio_large})+0.00000001 {refuse("invalid","L plus T exceeds the catalogue bore-dependent length limit");}
 if W<r.wmin || W>=P || !step(W,r.wstep) {refuse("invalid","W must satisfy the printed minimum, W < P and increment");}
 code+="-";
 code+="P"+g(P)+"-W"+g(W)+"-L"+g(L);
 params=#{P:g(P)+" mm",L:g(L)+" mm",W:g(W)+" mm"};
 let mat=t.material+"; "+t.surface;
 let description=code+": nominal catalogue dimensions ("+r.source+" "+r.page+"); "+mat+". Chamfers, relief and adhesive grooves (appearance, approximate): omitted.";
 let facts=#{code:code,typ:f.typ,row:r,P:P,L:L,W:W};
 #{configuration:f.typ+"-"+f.size, parameters:params, properties:#{part_number:code,description:description,material:mat,surface:"Nominal catalogue geometry",facts:facts}}
}

// Inverse mapping for code printing from a configured model.
fn fields(configuration, parameters) {
 let bits=configuration.split("-");
 let f=#{typ:bits[0]+"-"+bits[1],size:bits[2]};
 f.len=parse_float(parameters.L.to_string().split(" ")[0]);
 f.bore=parse_float(parameters.P.to_string().split(" ")[0]);
 f.width=parse_float(parameters.W.to_string().split(" ")[0]);
 f
}
