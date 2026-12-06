fn bad() { refuse("invalid", "Unsupported code: use an unambiguous catalogue stroke and lead, BC/BL/BR/BM mounting, listed motor power and sensor C or D; custom motor interfaces are unsupported"); }
fn resolve(fields) {
    let raw = fields.raw; raw.trim(); raw = raw.to_upper();
    let a=raw.split("-");
    if a.len()!=7 { bad(); }
    if a[0]!="E" || a[1]!="MCHE12" || (a[4]!="BC" && a[4]!="BL" && a[4]!="BR" && a[4]!="BM") { bad(); }
    if a[6]!="C" && a[6]!="D" { bad(); }
    let r=if a[4]=="BC" { table("dimensions",a[3]) } else { table("folded",a[4]+a[3]) };
    if r==() { bad(); }
    if table("interfaces",a[5])==() { bad(); }
    let found=false;
    for lead in r.lead_choices.to_string().split("|") { if a[2]=="L"+lead { found=true; } }
    if !found { bad(); }
    #{configuration:a[4]+"-"+a[3]+"-"+table("interfaces",a[5]).geometry_interface,parameters:#{},properties:#{part_number:raw,description:raw+"; screw drive robot; simplified enclosure, cover and motor envelope (appearance, approximate); motor sold separately",material:"Aluminum alloy",surface:"",stroke:a[3]}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
