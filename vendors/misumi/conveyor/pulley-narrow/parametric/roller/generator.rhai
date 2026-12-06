fn resolve(fields) {
 let code=fields.raw.to_upper();
 let r=table("sizes",code);
 if r==() { return refuse("invalid","Select a printed pulley type, diameter, bore specification and width combination; unsupported alterations are rejected"); }
 #{configuration:code,parameters:#{D:r.D,d:r.d,T:r.T,L:r.L,ell:r.ell,e1:r.e1,D1:r.D1,M:r.M,H:r.H,F:r.F,lip:r.lip,b:r.b,t:r.t},properties:#{part_number:code,description:"MISUMI flat belt hub pulley; crown interpolation, lining and knurl surface (appearance, approximate)",material:#{M1:"Aluminum alloy, clear anodized",M2:"General structural steel or carbon steel",M3:"Stainless steel"}[r.material]},provenance:#{source:"S1",page:"11-073"}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
