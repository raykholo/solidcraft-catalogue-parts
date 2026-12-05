fn resolve(fields) {
    let raw=fields.raw.to_upper(); raw.replace(" ","");
    let shape=`${raw}: expected WBK<two-digit bore><DF|DFD|DFF>; unsupported options`;
    if raw.len()<7 || !raw.starts_with("WBK") { refuse("invalid",shape); }
    let suffix=raw.sub_string(5);
    if !(suffix in ["DF","DFD","DFF"]) { refuse("invalid",shape); }
    if !"0123456789".contains(raw.sub_string(3,1)) || !"0123456789".contains(raw.sub_string(4,1)) { refuse("invalid",shape); }
    let row=table("units",raw);
    if row==() { refuse("invalid",`${raw}: bearing configuration not offered for this catalogue size`); }
    let description=`HIWIN ${raw} support unit; bearing configuration ${suffix}; internal bearing and retention details omitted (appearance, approximate).`;
    #{configuration:raw,parameters:#{},properties:#{part_number:raw,description:description,material:"Unspecified",precision:"",finish:"",bearing:""}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
