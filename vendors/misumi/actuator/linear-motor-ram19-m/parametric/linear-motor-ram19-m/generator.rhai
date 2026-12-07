fn match_type(raw,opts,typ) {
    let prefix=typ+"-";
    if !raw.starts_with(prefix) { return (); }
    let suffix=raw.sub_string(prefix.len());
    let f=suffix.split("-");
    if f.len()!=3 { return (); }
    let row=table("strokes",f[0]);
    if row==() { return (); }
    let drivers=opts.drivers.split("|");
    if !(f[1] in drivers) { return (); }
    let cables=opts.cables.split("|");
    if !(f[2] in cables) { return (); }
    let ordering="\""+raw+"\"";
    let desc="MISUMI linear motor actuator "+raw;
    desc+="; cross sections and cable exit (appearance, approximate)";
    let props=#{part_number:raw,description:desc,material:"Aluminum alloy; clear anodized"};
    #{configuration:f[0],parameters:#{ordering:ordering},properties:props}
}
fn resolve(fields) {
    let raw=fields.raw.to_upper();
    let opts=table("options","main");
    let types=opts.types.split("|");
    for typ in types {
        let result=match_type(raw,opts,typ);
        if result!=() { return result; }
    }
    refuse("invalid","Unsupported ordering code: select a catalogue stroke, driver and cable; B2/B3/B4 and series without body drawings are unsupported");
}
fn fields(configuration,parameters) {
    let raw = parameters.ordering; raw.replace("\\"", ""); #{raw:raw}
}
