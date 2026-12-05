fn digits(s) { if s == "" { return false; } for c in s.chars() { if !"0123456789".contains(c) { return false; } } true }
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let a = code.split("-");
    let d = table("dimensions", "0");
    if a.len()!=9 { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    let motor = a[6];
    if a[0]+"-"+a[1]!=d.model { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if a[2].len()!=2 { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !digits(a[2]) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !a[3].starts_with("S") { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !digits(a[3].sub_string(1)) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !(a[4] in ["BC","RC","BL","BR","BM"]) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !(a[8] in ["C0","C1","C2","C3"]) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !(a[5] in ["RA0","RA3","RA5"]) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if !(a[7] in ["NA","FA","HA","GD"]) { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    // Split into steps: as one expression this nests past SolidCraft's in-function depth limit (16).
    let motor_ok = motor=="Z";
    let motor_pm = motor.starts_with("P") || motor.starts_with("M");
    if !motor_ok && motor.len()>2 && motor_pm && motor.ends_with("W") { motor_ok = digits(motor.sub_string(1,motor.len()-2)); }
    if !motor_ok { return refuse("invalid", "Expected catalogue ordering fields: model-lead-Sstroke-direction-reducer-motor-mount-Csensors"); }
    if a[5]!="RA0" { return refuse("invalid", "Reducer geometry is unsupported; select RA0 (no reducer)"); }
    if !(a[2] in d.leads.to_string().split("|")) { return refuse("invalid", "Lead is not offered for this model"); }
    if table("strokes", parse_int(a[3].sub_string(1)).to_string())==() { return refuse("invalid", "Stroke must be a listed 50 mm increment"); }
    if a[4]!="BC" { return refuse("invalid", "Folded motor mounting is unsupported"); }
    if motor=="Z" { return refuse("invalid", "Customized motor requires unpublished installation dimensions"); }
    if !(motor.sub_string(1,motor.len()-2) in d.powers.to_string().split("|")) || motor=="M2000W" { return refuse("invalid", "Motor power/brand combination is not offered"); }
    if a[8]!="C0" { return refuse("invalid", "Sensor geometry is unsupported; select C0"); }
    if a[7] != (if d.mount_thread==0 { "FA" } else { "NA" }) { return refuse("invalid", "Accessory mounting geometry is unsupported"); }
    let row = table("codes", code);
    if row == () { return refuse("unsupported", "Unsupported code: use a listed stroke, direct connection, body mounting, no reducer and C0; custom motors require installation dimensions"); }
    #{ configuration: row.configuration.to_string(), parameters: #{}, properties: #{ part_number: code, description: row.description, material: "Aluminum alloy; chrome plated S45C rod" } }
}
fn fields(configuration, parameters) { #{ raw: configuration } }
