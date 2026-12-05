fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("sizes", code);
    if row == () {
        return refuse("invalid", "Unsupported pin code: select a catalogue type, diameter and fixed length; alterations are not offered");
    }
    #{ description: row.description, configuration: code, parameters: #{}, properties: #{part_number: code, description: row.description, material: "S45C equivalent", surface: "black oxide film"}, provenance: #{source: "S1", page: "10-005"} }
}
fn code(fields) { let raw=fields.raw; raw.trim(); raw.to_upper() }

fn describe(fields) { resolve(fields).properties.description }
fn no_match(raw) { "Unsupported pin code: select a catalogue type, diameter and fixed length; alterations are not offered" }
