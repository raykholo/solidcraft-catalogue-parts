// Only catalogue tables decide whether an ordering combination exists.
fn resolve(f) {
    let c = f.raw; c.trim(); c = c.to_upper(); let p=c.split("-");
    let msg="Unsupported code or option; use a listed catalogue stroke, lead, motor position, brand/power and sensor combination; custom motors require installation dimensions.";
    if p.len()!=7 { return refuse("invalid",msg); }
    if p[0]!="E" || p[1]!=table("options", "0").type.sub_string(2) { return refuse("invalid",msg); }
    let found=false;
    for i in 0..144 {
        let o=table("options", i.to_string());
        if p[2]=="L"+o.lead.to_string() && p[4]==o.position && p[5]==o.brand+o.power.to_string() && p[6]==o.sensor { found=true; }
    }
    let key=p[4]+"-"+p[3]; let r=table("sizes",key);
    if !found || r==() { return refuse("invalid",msg); }
    #{configuration:key,parameters:#{},properties:#{part_number:c,description:"MISUMI "+c+"; guide built-in actuator; motor purchased separately. Cover thickness, internal profile and motor illustration (appearance, approximate).",material:"Aluminum alloy; clear anodized",key:key}}
}
fn fields(configuration, parameters) {
    let a=configuration.split("-");
    for i in 0..144 {
        let o=table("options",i.to_string());
        if o.position==a[0] {
            let raw = o.type;
            raw += "-L";
            raw += o.lead.to_string();
            raw += "-";
            raw += a[1];
            raw += "-";
            raw += a[0];
            raw += "-";
            raw += o.brand;
            raw += o.power.to_string();
            raw += "-";
            raw += o.sensor;
            return #{raw:raw};
        }
    }
    return refuse("invalid","Unknown actuator configuration");
}
