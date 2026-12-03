// Dimension and option validation uses only the cited package tables.
fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper();
    let a=code.split("-");
    if a.len()<4 { refuse("invalid", "Unsupported ordering configuration: incomplete ordering code"); }
    let b=parse_int(a[2]); let l=parse_int(a[3]);
    let ribs=if a.len()>4 { parse_int(a[4]) } else { 0 };
    if ribs<1 { refuse("invalid", "Number of ribs must be a positive integer"); }
    if ribs*50>2*l+160 { refuse("invalid", "Number of ribs exceeds the catalogue limit (2L+160)/50"); }
    let key=a[0]+"-"+a[1];
    for i in 4..a.len() { key+="-"+a[i]; }
    let row=table("variants",key);
    if row==() { refuse("invalid", "Unsupported ordering configuration: motor, belt and alteration choices must match a catalogue example in codes.txt"); }
    let range=table("ranges",b);
    if range==() { refuse("invalid", "Unsupported B/L combination: consult the catalogue width versus pulley centre distance table"); }
    if l<range.L_min || l>range.L_max || l%range.L_step!=0 { refuse("invalid", "Unsupported B/L combination: consult the catalogue width versus pulley centre distance table"); }
    if row.light_length>0 && row.light_start+row.light_length>l { refuse("invalid", "L cannot contain the specified luminous area"); }
    if row.ribs>0 && row.ribs>(2*l+160)/50 { refuse("invalid", "Number of ribs exceeds the catalogue limit (2L+160)/50"); }
    let x=if row.drive_x==row.L/2.0 { l/2.0 } else { row.drive_x };
    let my=if row.reverse==1 { -b/2.0-60 } else { b/2.0 };
    let motor_x = if row.drive_x==row.L/2.0 { "L / 2 - motor_length / 2" } else { `${row.drive_x} mm - motor_length / 2` };
    let motor_y = if row.reverse==1 { "-B / 2 - motor_span" } else { "B / 2" };
    let rib_count = if ribs<2 { 1 } else { ribs/2 };
    #{configuration:row.configuration,parameters:#{B:`${b} mm`,L:`${l} mm`,rib_count:`${rib_count} mm`,motor_x:motor_x,motor_y:motor_y},properties:#{part_number:code,configuration:row.configuration,B:b,L:l,ribs:ribs,drive_x:x}}
}
fn fields(configuration, parameters) {
    let a=configuration.split("-");
    a[2]=parameters.B.split(" ")[0]; a[3]=parameters.L.split(" ")[0];
    let code=a[0]; for i in 1..a.len() { code+="-"+a[i]; }
    #{raw:code}
}
