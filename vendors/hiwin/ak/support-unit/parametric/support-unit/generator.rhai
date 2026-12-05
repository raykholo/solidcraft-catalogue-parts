// Only catalogue rows are dimension sources. Catch-all preserves unsupported-option refusals.
fn resolve(fields) {
    let raw = fields.raw.to_upper();
    let family = "AK";
    let shape = `${raw}: expected ${family}<two-digit size>[B][C3|C5|C7][N]; unsupported options`;
    if !raw.starts_with(family) || raw.len() < 4 { refuse("invalid", shape); }
    let size = raw.sub_string(2,2);
    if !"0123456789".contains(size.sub_string(0,1)) || !"0123456789".contains(size.sub_string(1,1)) { refuse("invalid", shape); }
    let tail = raw.sub_string(4);
    let bearing = "";
    if tail.starts_with("B") { bearing = "B"; tail = tail.sub_string(1); }
    let precision = "";
    for pr in ["C3","C5","C7"] {
        if tail.starts_with(pr) { precision=pr; tail=tail.sub_string(2); break; }
    }
    let finish = tail;
    if finish != "" && finish != "N" { refuse("invalid", shape); }
    let key = family + size;
    let row = table("units",key);
    if row == () { refuse("invalid", `${raw}: size not offered in the catalogue`); }
    if bearing != "" && (!(family in ["AK","EK"]) || !(size in ["20","25"])) {
        refuse("invalid", `${raw}: optional B bearing is not offered for this family and size (p.4)`);
    }
    if size == "05" && !(precision in ["","C7"]) { refuse("invalid", `${raw}: size 05 is offered only with C7 precision (p.4)`); }
    let prec = if precision == "" { "unspecified" } else { precision };
    let surface = if finish == "N" { "nickel plating" } else { "blackening" };
    let description = `HIWIN ${raw} support unit; precision ${prec}; finish ${surface}; internal bearing and retention details omitted (appearance, approximate).`;
    #{configuration:raw,parameters:#{},properties:#{part_number:raw,description:description,material:"Unspecified",precision:precision,finish:finish,bearing:bearing}}
}
fn fields(configuration, parameters) { #{raw:configuration} }
