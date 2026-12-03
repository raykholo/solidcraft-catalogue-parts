// Exact table of supported order codes, generated only from cited catalogue rows.
fn resolve(fields) {
    let code = fields.raw.trim().to_upper();
    let row = table("codes", code);
    if row == () { refuse("unsupported", "Unsupported code: use a listed stroke, catalogue motor direction, body mounting, no reducer and C0 through C3; custom motors require installation dimensions"); }
    #{ configuration: row.configuration.to_string(), parameters: #{}, properties: #{ part_number: code, stroke: row.stroke, lead: row.lead, motor: row.motor, sensors: row.sensors, direction: row.direction, description: row.description, material: "Aluminum alloy; chrome plated S45C rod" } }
}
fn fields(configuration, parameters) { #{ raw: configuration } }
