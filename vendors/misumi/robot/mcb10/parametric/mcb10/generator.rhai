fn digits(s) { if s.len()==0 { return false; } for ch in s.chars() { if !"0123456789".contains(ch) { return false; } } true }
// Catalogue-backed ordering resolver. All series dimensions live in tables.
fn letters(s) { if s.len()==0 { return false; } for ch in s.chars() { if !"ABCDEFGHIJKLMNOPQRSTUVWXYZ".contains(ch) { return false; } } true }
fn series_token(s) {
    let letters_seen=false; let numbers_seen=false;
    for ch in s.chars() {
        if "0123456789".contains(ch) { numbers_seen=true; }
        else if "ABCDEFGHIJKLMNOPQRSTUVWXYZ".contains(ch) && !numbers_seen { letters_seen=true; }
        else { return false; }
    }
    letters_seen && numbers_seen
}
fn reject_shape() {
    refuse("invalid", "Invalid ordering code: expected TYPE-L<lead>-<stroke>-<position>-<brand><power>-<sensor>");
}
fn resolve(fields) {
    let raw = fields.raw.trim().to_upper();
    let v = raw.split("-");
    if v.len()!=7 || v[0]!="E" { reject_shape(); }
    if !series_token(v[1]) || !letters(v[4]) || !letters(v[6]) || v[6].len()!=1 { reject_shape(); }
    if v[5].len()<2 || !letters(v[5].sub_string(0,1)) || !digits(v[5].sub_string(1)) { reject_shape(); }
    let typ="E-"+v[1];
    // The package contains exactly one series row, keyed by its catalogue type.
    if !v[2].starts_with("L") { reject_shape(); }
    let ls=v[2].sub_string(1);
    if !digits(ls) { reject_shape(); }
    if !digits(v[3]) { reject_shape(); }
    if ls.starts_with("0") || v[3].starts_with("0") { reject_shape(); }
    let o=table("ordering",typ);
    if o==() { refuse("invalid","Unsupported series for this generator"); }
    let expected=table("dimensions","lead","value");
    if ls!=expected.to_string() { refuse("invalid","Unsupported lead for this series"); }
    let row=table("strokes",v[3]);
    if row==() { refuse("invalid","Unsupported stroke: select a cited catalogue stroke"); }
    let lead=expected; let stroke=row.stroke;
    if !(v[4] in o.positions.split("|")) { refuse("invalid","Unsupported motor position: only the dimensioned primary layout is modelled"); }
    let mp=v[5];
    if mp.len()<2 { reject_shape(); }
    let brand=mp.sub_string(0,1); let power=mp.sub_string(1);
    if !digits(power) { reject_shape(); }
    if brand=="Z" { refuse("invalid","Custom motor Z requires separately supplied shaft and installation dimensions"); }
    if !(brand in o.brands.split("|")) { refuse("invalid","Unsupported motor brand"); }
    if power!=o.power.to_string() { refuse("invalid","Unsupported motor power for this series"); }
    if !(v[6] in o.sensors.split("|")) { refuse("invalid","Unsupported sensor position"); }
    let pos=v[4];let sensor=v[6];
    let code=`${typ}-L${lead}-${stroke}-${pos}-${brand}${power}-${sensor}`;
    let description=`MISUMI Economy belt-driven single axis robot ${code}. Catalogue envelope and mounting holes; motor supplied separately. Internals, outline details and unlabelled hole coordinates (appearance, approximate).`;
    #{configuration:stroke.to_string(),parameters:#{stroke:`${stroke} mm`,ordering_code:code},
      properties:#{part_number:code,description:description,material:"Aluminum alloy; clear anodized",position:pos,brand:brand,sensor:sensor}}
}
fn fields(configuration,parameters) {
    let v=parameters.ordering_code.split("-");
    let stroke=parameters.stroke.to_string().split(" ")[0];
    let code=v[0]+"-"+v[1]+"-"+v[2]+"-"+stroke+"-"+v[4]+"-"+v[5]+"-"+v[6];
    #{raw:code}
}
