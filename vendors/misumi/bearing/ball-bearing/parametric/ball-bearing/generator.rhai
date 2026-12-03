fn resolve(fields) {
    let c = fields.raw; c.trim(); c = c.to_upper();
    let r = table("sizes", c);
    if r == () { refuse("invalid", "Unsupported bearing code or option: select an available row in the 2025 catalogue"); }
    if r.available != 1 { refuse("invalid", "Unavailable for sale in the 2025 catalogue"); }
    #{ configuration: c, parameters: #{}, properties: #{part_number: c,
       description: `MISUMI Economy bearing ${c}; nominal catalogue envelope; internals omitted (appearance, approximate)`,
       material: r.material, surface: ""} }
}
fn fields(configuration, parameters) { #{raw: configuration} }
fn no_match(raw) { refuse("invalid", "Unsupported bearing code or option: select an available row in the 2025 catalogue"); }
