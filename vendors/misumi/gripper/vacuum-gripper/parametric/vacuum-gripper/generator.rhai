// OPEN is a presentation option, never a vendor ordering suffix.
fn resolve(fields) {
    let trimmed = fields.raw; trimmed.trim();
    let code = trimmed.to_upper();
    let row = table("codes", code);
    if row == () {
        if code.ends_with(" OPEN") {
            let order = code.sub_string(0, code.len()-5);
            let base = table("codes", order);
            if base != () { return refuse("invalid", "Vacuum grippers have no jaw stroke"); }
        }
        if code.contains(" ") { return refuse("invalid", "Unsupported pose; use the drawn pose or the open total-travel endpoint"); }
        return refuse("invalid", "Unsupported catalogue combination; select a listed model, its printed protocol, and L1, L3 or L5");
    }
    let pose = if row.opening == 1 { "open total-travel endpoint" } else { "drawn pose" };
    let description = "MISUMI Economy electric gripper " + row.part_number + "; " + pose + "; housing and jaw outline (appearance, approximate); no accessory fingers or cups";
    #{configuration: row.configuration, parameters: #{opening: row.opening.to_string()}, properties: #{part_number: row.part_number, opened: row.opening == 1, description: description, material: "Aluminum alloy", surface: "anodized"}}
}
fn fields(configuration, parameters) {
    let model = table("models", configuration);
    let pose = if parameters.opening.to_string() == "1" { " OPEN" } else { "" };
    #{raw: model.stem + "-" + model.protocol + "-L5" + pose}
}
