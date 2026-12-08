fn resolve(fields) {
 let code = fields.raw.to_upper();
 let keys = ["C-ROFAN15-5-L25", "C-ROFAN15-5-L30", "C-ROFAN15-6-L25", "C-ROFAN15-6-L40", "C-ROFAN15-6-L50", "C-ROFAN20-6-L25", "C-ROFAN20-6-L40", "C-ROFAN20-8-L25", "C-ROFAN20-8-L30", "C-ROFAN20-8-L35", "C-ROFAN20-8-L50", "C-ROFAN20-8-L60", "C-ROFAN25-6-L25", "C-ROFAN25-6-L40", "C-ROFAN25-8-L50", "C-ROFAN30-8-L50", "C-ROFAN30-8-L60", "C-ROFAN30-10-L50", "C-ROFAN30-10-L60", "C-ROFAN30-10-L70", "C-ROFAN30-12-L25", "C-ROFAN30-12-L30", "C-ROFAN30-12-L40", "C-ROFAN40-10-L40", "C-ROFAN40-15-L25", "C-ROFAN40-15-L30", "C-ROFAN50-20-L30", "C-ROFAN50-20-L50", "C-ROFAC15-6-L25-H0.8", "C-ROFAC15-6-L50-H0.8", "C-ROFAC20-8-L25-H0.8", "C-ROFAC20-8-L30-H0.8", "C-ROFAC20-8-L40-H0.8", "C-ROFAC20-8-L50-H0.8", "C-ROFAC30-12-L30-H0.8", "C-ROFAC30-12-L40-H0.8", "C-ROFAC30-12-L50-H0.8", "C-ROFAC30-12-L60-H0.8", "C-ROFAC40-10-L30-H0.8", "C-ROFAC40-10-L40-H0.8", "C-ROFAC40-10-L60-H0.8", "C-ROFAC50-15-L50-H0.8", "C-ROFAC50-15-L60-H0.8"];
 if !(code in keys) { return refuse("invalid", "Select a catalogue type, diameter, bore and width combination; crown requires H0.8; alterations are unsupported"); }
 let r = table("sizes",code);
 #{configuration: code, parameters: #{D:r.D,d:r.d,L:r.L,d1:r.d1,D1:r.D1,B:r.B,H:r.H}, properties: #{part_number:code,description:"MISUMI medium flat belt idler; nominal catalogue dimensions; crown interpolation (appearance, approximate)",material:"Aluminum alloy, clear anodized; bearings"}, provenance: #{source:r.source,page:r.page}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
