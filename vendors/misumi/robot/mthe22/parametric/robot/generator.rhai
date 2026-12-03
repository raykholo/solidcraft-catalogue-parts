fn bad() { refuse("invalid", "Unsupported code: use an unambiguous catalogue stroke and lead, BC direct mounting, listed Panasonic power and sensor C or D; custom motors and folded mounting are unsupported"); }
fn resolve(fields) {
    let raw = fields.raw; raw.trim(); raw = raw.to_upper();
    let a=raw.split("-");
    if a.len()!=7 { bad(); }
    if a[0]!="E" || a[1]!="MTHE22" || a[4]!="BC" { bad(); }
    if a[6]!="C" && a[6]!="D" { bad(); }
    let r=table("dimensions",a[3]);
    if r==() { bad(); }
    if a[5]!="P"+r.power.to_string() { bad(); }
    let found=false;
    for lead in r.lead_choices.to_string().split("|") { if a[2]=="L"+lead { found=true; } }
    if !found { bad(); }
    #{configuration:raw,parameters:#{},properties:#{part_number:raw,description:raw+"; screw drive robot; simplified enclosure, cover and motor envelope (appearance, approximate); motor sold separately",material:"Aluminum alloy",surface:"",stroke:a[3]}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
