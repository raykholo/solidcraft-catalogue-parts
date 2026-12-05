fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    if code.ends_with("-S") || code.ends_with("-SET") {
        return refuse("invalid", "Support-unit bundles -S and -SET are unsupported: the catalogue does not specify the included support models");
    }
    let r=table("brackets",code);
    if r==() { return refuse("invalid", "Unsupported bracket code or shaft height; choose a listed catalogue bracket"); }
    let lo=r.h_tol_minus.to_string();
    // Python num() represents zero as an integer; the source CSV retains that spelling.
    let hi=r.h_tol_plus.to_string();
    let desc="MISUMI Economy motor bracket "+code+". A6061, clear anodized. ";
    desc+="Pilot bore D H8; nominal dimensions, tolerances echoed only. ";
    desc+="Shaft height h tolerance -"+lo+"/+"+hi+" mm. ";
    desc+="Edge breaks and corner chamfers (appearance, approximate) omitted. Bracket only; no support units.";
    #{configuration:code,parameters:#{},properties:#{part_number:code,description:desc,material:"A6061; clear anodized"}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
