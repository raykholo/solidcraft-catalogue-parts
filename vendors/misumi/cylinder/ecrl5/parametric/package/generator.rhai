// Exact table of supported order codes, generated only from cited catalogue rows.
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("codes", code);
    if row == () { refuse("unsupported", "Unsupported code: use a listed stroke, direct connection, body mounting, no reducer and C0; custom motors require installation dimensions"); }
    #{ configuration: row.configuration.to_string(), parameters: #{}, properties: #{ part_number: code, description: row.description, material: "Aluminum alloy; chrome plated S45C rod" } }
}
fn fields(configuration, parameters) { #{ raw: configuration } }
