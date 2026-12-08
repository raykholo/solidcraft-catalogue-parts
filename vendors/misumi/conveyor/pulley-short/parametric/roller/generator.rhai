fn resolve(fields) {
 let code=fields.raw.to_upper();
 let keys=["C-HBPA20-P5-6", "C-HBPA20-P5-11", "C-HBPA20-P8-6", "C-HBPA20-P8-11", "C-HBPA30-P6-11", "C-HBPA30-P8-11", "C-HBPA30-P10-16", "C-HBPA30-P12-6", "C-HBPA40-P10-11", "C-HBPA30-N8-21", "C-HBPA30-N10-11", "C-HBPA30-N10-21", "C-HBPA35-N12-16", "C-HBPA40-N12-11", "C-HBPA40-N12-16", "C-HBPA50-N12-32", "C-HBPAH20-P5-11", "C-HBPAH20-P8-11", "C-HBPAH30-P6-11", "C-HBPAH30-P8-11", "C-HBPAH30-P10-16", "C-HBPAH35-P12-11", "C-HBPAH40-P10-11", "C-HBPAH40-P10-16", "C-HBPAH30-N8-21", "C-HBPAH30-N10-11", "C-HBPAH30-N10-16", "C-HBPAH30-N10-21", "C-HBPAH35-N12-16", "C-HBPAH40-N12-11", "C-HBPAH40-N12-16", "C-HBPAH50-N12-32"];
 if !(code in keys) { return refuse("invalid","Select a printed pulley type, diameter, bore specification and width combination; unsupported alterations are rejected"); }
 let r=table("sizes",code);
 #{configuration:code,parameters:#{D:r.D,d:r.d,T:r.T,L:r.L,ell:r.ell,e1:r.e1,D1:r.D1,M:r.M,H:r.H,F:r.F,lip:r.lip,b:r.b,t:r.t},properties:#{part_number:code,description:"MISUMI flat belt hub pulley; crown interpolation, lining and knurl surface (appearance, approximate)",material:r.material},provenance:#{source:r.source,page:r.page}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
