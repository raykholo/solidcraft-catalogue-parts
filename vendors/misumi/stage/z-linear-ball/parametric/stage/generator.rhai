// Configurations and provenance come entirely from the source catalogue tables.
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    // Reject from the small base/option tables before reading configurations.
    let bits = code.split("-");
    let base = if bits.len() >= 2 { bits[0]+"-"+bits[1] } else { code };
    if table("stages", base) == () {
        return refuse("invalid", "Unsupported catalogue size or ordering code");
    }
    let selected = if bits.len() == 2 { "default" } else { bits[2] };
    if bits.len() > 3 || table("alterations", selected) == () {
        return refuse("invalid", "Unsupported alteration; select a single option listed for this family");
    }
    let cfg = table("configurations", code);
    let option = table("alterations", cfg.option);
    let info = table("family", "family");
    let description = `${code}: MISUMI Economy manual positioning stage, neutral travel. `
        + `Alteration: ${option.description}. `
        + "Guide and feed internals omitted; guide clearance, plate thickness split, support webs, "
        + "feed and clamp shapes (appearance, approximate). Nominal catalogue mounting interfaces.";
    #{ configuration: code, parameters: #{}, properties: #{part_number: code,
       base_code: cfg.base, option: cfg.option, description: description, material: info.material} }
}
fn fields(configuration, parameters) { #{raw: configuration} }
