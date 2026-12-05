fn resolve(fields) {
    let raw=fields.raw.to_upper();
    let opts=table("options","main");
    for typ in opts.types.split("|") {
        let prefix=typ+"-";
        if raw.starts_with(prefix) {
            let f=raw.sub_string(prefix.len()).split("-");
            if f.len()==3 {
                let row=table("strokes",f[0]);
                if row!=() && f[1] in opts.drivers.split("|") && f[2] in opts.cables.split("|") {
                    return #{configuration:f[0],parameters:#{ordering:"\""+raw+"\""},properties:#{part_number:raw,description:"MISUMI linear motor actuator "+raw+"; cross sections and cable exit (appearance, approximate)",material:"Aluminum alloy; clear anodized"}};
                }
            }
        }
    }
    refuse("invalid","Unsupported ordering code: select a catalogue stroke, driver and cable; B2/B3/B4 and series without body drawings are unsupported");
}
fn fields(configuration,parameters) {
    #{raw:parameters.ordering.replace("\"", "")}
}
