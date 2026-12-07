fn invalid_order(code) {
        let bits = code.split("-");
        if bits.len() != 7 { return (); }
            let model = bits[0] + "-" + bits[1];
            let dims = table("dimensions", "0");
            if dims == () { return (); }
                if !(bits[2] in dims.leads.to_string().split("|")) { return refuse("invalid", "Lead is not offered for this model"); }
                let stroke = bits[3].sub_string(1);
                if table("strokes", stroke) == () { return refuse("invalid", "Stroke must be a listed 50 mm increment"); }
                if !(bits[4] in ["BC", "BL", "BR", "BM"]) { return refuse("invalid", "Motor direction is not offered by this family"); }
                if bits[5] == "Z" { return refuse("invalid", "Customized motor requires unpublished installation dimensions"); }
                return refuse("invalid", "Motor power/brand combination is not offered");
    ()
}
fn lookup_orders(key) {
    let row = table("orders_0", key);
    if row != () { return row; }
    let row = table("orders_1", key);
    if row != () { return row; }
    let row = table("orders_2", key);
    if row != () { return row; }
    let row = table("orders_3", key);
    if row != () { return row; }
    let row = table("orders_4", key);
    if row != () { return row; }
    ()
}
fn lookup_values(key) {
    let row = table("values_0", key);
    if row != () { return row; }
    let row = table("values_1", key);
    if row != () { return row; }
    let row = table("values_2", key);
    if row != () { return row; }
    ()
}
fn lookup_order_ids(key) {
    let row = table("order_ids_0", key);
    if row != () { return row; }
    let row = table("order_ids_1", key);
    if row != () { return row; }
    ()
}
// Catalogue orders select stroke configurations and factored option parameters.
fn resolve(fields) {
    let code = fields.raw;
    code.trim();
    code = code.to_upper();
    let row = lookup_orders(code);
    if row == () { let error = invalid_order(code); if error != () { return error; } }
    if row == () { return refuse("unsupported", "Unsupported code: use a listed stroke, catalogue motor direction, body mounting, no reducer and C0 through C3; custom motors require installation dimensions"); }
    let params = #{ order_code: lookup_orders(code).order_id.to_string() };
    for i in 0..406 {
        let selector = table("selectors", i.to_string());
        let key = selector.parameter.to_string();
        let lookup = key;
        let axes = selector.axes.to_string();
        if axes != "" {
            for axis in axes.split("|") {
                lookup += "|" + row[axis].to_string();
            }
        }
        if axes == "" { continue; }
        params[key] = lookup_values(lookup).value.to_string();
    }

    let properties = #{ part_number: code, stroke: row.stroke, lead: row.lead, motor: row.motor, sensors: row.sensors, direction: row.direction, description: row.description, material: "Aluminum alloy; chrome plated S45C rod" };
    #{ configuration: row.configuration.to_string(), parameters: params, properties: properties }
}
fn fields(configuration, parameters) {
    let row = table("codes", configuration);
    // Find the exact order through the selector parameters retained by resolve.
    #{ raw: lookup_order_ids(parameters.order_code.to_string()).code }
}
