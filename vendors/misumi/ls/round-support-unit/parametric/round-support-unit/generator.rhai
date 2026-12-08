// Exact table lookup; unlisted options receive an actionable refusal.
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("sizes", code);
    if row == () {
        return refuse("invalid", "Unsupported type or bearing size; choose a catalogue support unit of size 8, 10, 12 or 15.");
    }
    #{configuration: code, parameters: #{}, properties: #{part_number: code,
      description: "MISUMI Economy lead screw support " + code + "; internal bearings omitted; fixed-side opening (appearance, approximate).",
      material: "S45C equivalent; black oxide"}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
