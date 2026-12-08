fn resolve(fields) {
    // Ordering codes are read in any letter case; the table keys are spelled "HSS A x B x C".
    let key = fields.section.to_upper();
    key.replace(" X ", " x ");
    let wall = table("sections", key, "design_wall_in");
    if wall == () { return refuse("invalid", "Not listed in the Atlas A500 table"); }
    let length = 1000.0;
    if fields.length != () { length = parse_float(fields.length.to_string()); }
    if length < 1.0 || length > 12000.0 { return refuse("invalid", "Length must be between 1 and 12000 mm"); }
    #{configuration:key, parameters:#{width:parse_float(table("sections", key, "od_in").to_string())*25.4,
        height:parse_float(table("sections", key, "od_in").to_string())*25.4, wall:parse_float(wall.to_string())*25.4, length:length}}
}
