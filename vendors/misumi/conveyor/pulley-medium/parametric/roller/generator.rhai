fn resolve(fields) {
 let code = fields.raw.to_upper();
 let keys = ["C-ROBAC15-N8-25", "C-ROBAC15-N8-30", "C-ROBAC15-N8-40", "C-ROBAC15-N8-50", "C-ROBAC20-N8-25", "C-ROBAC20-N8-30", "C-ROBAC20-N8-40", "C-ROBAC20-N8-50", "C-ROBAC30-N12-30", "C-ROBAC30-N12-40", "C-ROBAC30-N12-50", "C-ROBAC30-N12-60", "C-ROBAC40-N12-30", "C-ROBAC40-N12-40", "C-ROBAC40-N12-50", "C-ROBAC40-N12-60", "C-ROBAC50-N20-50", "C-ROBAC50-N20-60"];
 if !(code in keys) { return refuse("invalid", "Select a catalogue type, diameter, bore and width combination; only N keyway bores are offered; alterations are unsupported"); }
 let r = table("sizes",code);
 #{configuration: code, parameters: #{D:r.D,d:r.d,L:r.L,H:r.H,K:r.K,M:r.M,ell:r.ell,b:r.b,t:r.t}, properties: #{part_number:code,description:"MISUMI medium flat belt pulley; nominal catalogue dimensions; crown interpolation (appearance, approximate)",material:"Aluminum alloy, clear anodized"}, provenance: #{source:r.source,page:r.page}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
