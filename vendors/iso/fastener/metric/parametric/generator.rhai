fn no_match(raw) { "No catalogue configuration: use ISO 4762/7380/10642/4017 M<size>x<length>, ISO 4032 M<size>, or ISO 7089 <size>; unsupported size, length or suffix" }
fn resolve(fields) {
    let raw = fields.raw; raw.trim();
    let code = raw.to_upper();
    let suffix = "";
    for opt in ["-8.8", "-10.9", "-12.9", "-A2", "-A4"] {
        if code.ends_with(opt) {
            suffix = opt.sub_string(1);
            code = code.sub_string(0, code.len() - opt.len());
            break;
        }
    }
    let a = table("aliases", code);
    if a == () { return refuse("invalid", no_match(fields.raw)); }
    let r = table("configurations", a.configuration);
    if r == () { return refuse("invalid", no_match(fields.raw)); }
    #{ configuration: a.configuration, parameters: #{L: a.L},
       properties: #{part_number: raw.to_upper(), description: raw.to_upper() + ": dimensions per REYHER Technical Information; socket depth, crown, bore and omitted edge details (appearance, approximate). Property class/material suffix is metadata only.",
                     material: if suffix == "" { "Unspecified" } else { suffix }, surface: "", configuration: a.configuration} }
}
