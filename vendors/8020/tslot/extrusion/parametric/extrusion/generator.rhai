// Resolver reads catalogue rows; cut-length notation is a documented convention.
fn resolve(fields) {
    let key = fields.profile.to_string();
    let row = table("profiles", key);
    if row == () { return refuse("invalid", "unknown profile " + key + "; 1040 is not offered"); }
    let length = fields.length.to_float();
    let minimum = table("limits", "length_min", "value").to_float();
    if length < minimum || length > row.max_length.to_float() { return refuse("invalid", "length outside 0.5 to 242 inches"); }
    let code = code_template(fields);
    #{configuration: key, parameters: #{length: (length * 25.4).to_string()},
      properties: #{part_number: code, profile: key, length_in: length,
        description: "80/20 " + key + " T-slot aluminium extrusion, " + length.to_string() + " in. Not made, endorsed or checked by 80/20. Clear anodize colour (appearance, approximate).",
        material: "6063-T6 aluminium; clear anodize"}}
}
