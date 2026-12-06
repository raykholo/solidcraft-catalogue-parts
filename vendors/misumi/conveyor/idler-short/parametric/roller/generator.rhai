fn resolve(fields) {
 let code=fields.raw.to_upper();
 let keys=["C-HBGA15-6", "C-HBGA20-6", "C-HBGA20-11", "C-HBGA25-11", "C-HBGA30-11", "C-HBGA15-16", "C-HBGA20-16", "C-HBGA25-16", "C-HBGA30-16", "C-HBGA35-16", "C-HBGA40-16", "C-HBGA15-21", "C-HBGA20-21", "C-HBGA25-21", "C-HBGA30-21", "C-HBGA35-21", "C-HBGA40-21", "C-HBGA50-21", "C-HBGA15-27", "C-HBGA20-27", "C-HBGA25-27", "C-HBGA30-27", "C-HBGA40-27", "C-HBGA50-27", "C-HBGA20-32", "C-HBGA25-32", "C-HBGA30-32", "C-HBGA40-32", "C-HBGA50-32", "C-HBGCA20-11", "C-HBGCA25-11", "C-HBGCA30-11", "C-HBGCA15-16", "C-HBGCA20-16", "C-HBGCA25-16", "C-HBGCA30-16", "C-HBGCA35-16", "C-HBGCA40-16", "C-HBGCA15-21", "C-HBGCA20-21", "C-HBGCA25-21", "C-HBGCA30-21", "C-HBGCA35-21", "C-HBGCA40-21", "C-HBGCA50-21", "C-HBGCA20-27", "C-HBGCA30-27", "C-HBGCA50-27", "C-HBGCA30-32"];
 if !(code in keys) { return refuse("invalid","Select a printed type, diameter and width combination; unsupported widths, bores and alterations are rejected"); }
 let r=table("sizes",code);
 #{configuration:code,parameters:#{D:r.D,T:r.T,L:r.L,d:r.d,P:r.P,dh:r.dh,B:r.B,offset:r.offset,H:r.H,F:r.F,lip:r.lip},properties:#{part_number:code,description:"MISUMI flat belt idler; crown interpolation and bearing internals (appearance, approximate)",material:r.material},provenance:#{source:r.source,page:r.page}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
