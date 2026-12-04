fn resolve(fields) { let code = fields.code.to_upper(); let row = table("configurations", code); if row == () { return refuse("invalid", "No dimensioned catalogue size and series for " + code); } #{configuration: code, parameters: #{}} }
fn code(fields) { fields.code.to_upper() }
