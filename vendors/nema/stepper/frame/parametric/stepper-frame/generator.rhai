fn resolve(fields) {
    let c = fields.raw.to_upper(); c.trim();
    if !c.starts_with("NEMA") { return refuse("invalid", "Use NEMA frames 17 and 23"); }
    c.replace("NEMA", ""); c.replace("MM", ""); c.replace("X", " "); c.replace("-", " ");
    let bits = []; for b in c.split(" ") { if b != "" { bits.push(b); } }
    if bits.len < 2 || bits.len > 3 { return refuse("invalid", "Use NEMA17-40 or NEMA23-56 with D/R/DS"); }
    let r = table("frames", bits[0]);
    if r == () { return refuse("invalid", "Supported NEMA frames are 17 and 23"); }
    let l = parse_float(bits[1]);
    if l < r.min_l || l > r.max_l { return refuse("invalid", "Body length outside printed envelope bounds"); }
    let opt = if bits.len == 3 { bits[2] } else { "R" };
    if opt != "R" && opt != "D" && opt != "DS" { return refuse("invalid", "Use shaft option D, R or DS"); }
    let p = #{};
    for key in ["square","spacing","pilot","pilot_h","shaft","shaft_l","flat_l","flat_height","rear_l","hole","hole_depth"] { p[key] = r[key]; }
    p.length = l; p.flat = if opt == "D" { 1 } else { 0 }; p.rear = if opt == "DS" { 1 } else { 0 };
    let part_number=`NEMA${bits[0]}-${l}-${opt}`;
    #{configuration: bits[0], parameters: p, properties: #{part_number: part_number, description: "NEMA mounting interface; plain body envelope", material: "Unspecified", surface: ""}}
}
fn fields(configuration, parameters) { #{raw: `NEMA${configuration}-${parameters.length}-R`} }
fn no_match(raw) { return refuse("invalid", "Use NEMA frames 17 and 23"); }
