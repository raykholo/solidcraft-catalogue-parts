fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let row = table("sizes", code);
    if row == () {
        return refuse("invalid", "Choose a listed E-ANB, E-ANBN, E-ANBS or E-ANBNS M-L combination; L120 is S45C only.");
    }
    #{configuration: code, parameters: #{}, properties: #{part_number: code,
      description: "MISUMI Economy adjusting stopper screw with lock nut " + code,
      material: row.material}}
}
fn fields(configuration, parameters) { #{raw: configuration} }
