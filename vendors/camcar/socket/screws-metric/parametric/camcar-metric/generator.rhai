// All combinations and their geometry parameters are derived from cited CSVs.
// The resolver never accepts a combination absent from the catalogue join.
fn no_match(raw) {
    "No catalogue configuration: use CC-<socket-head|button-head|flat-head|set>-M<diameter>x<standard length>-<HEX|TORXPLUS>[-I|-III]"
}
fn resolve(fields) {
    let raw = fields.raw; raw.trim();
    let code = raw.to_upper();
    let a = table("aliases", code);
    if a == () { return refuse("invalid", no_match(fields.raw)); }
    let r = table("configurations", a.configuration);
    if r == () { return refuse("invalid", no_match(fields.raw)); }
    #{ configuration: a.configuration, parameters: #{},
       properties: #{part_number: code, description: r.description,
                     material: "Alloy steel", surface: "", configuration: a.configuration} }
}
