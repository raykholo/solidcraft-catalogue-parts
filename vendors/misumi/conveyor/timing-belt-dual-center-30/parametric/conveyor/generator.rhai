// Catalogue selection only; dimensions are read from generated tables.
// The alteration fields (after the ninth), in their own function: inside resolve() the loop nests past
// SolidCraft's in-function expression depth limit (16).
fn alterations(a, l, ar) {
    let reverse=0; let position=0; let bracket=0; let seen=[];
    for i in 9..a.len() {
        let token=a[i]; let key=alteration_key(token);
        if key in seen { refuse("invalid","Duplicate alteration"); }
        seen.push(key);
        // One flat step per alteration: an else-if chain nests a level per branch (SolidCraft's in-function depth limit is 16).
        if token=="MK" && ar.MK==1 { reverse=1; continue; }
        if token=="SCB" {
            if a[5]!="SCM" { refuse("invalid","SCB requires a variable speed motor"); }
            bracket=1; continue;
        }
        if token.starts_with("MP") && ar.MP_min>0 {
            position=parse_int(token.sub_string(2));
            if l<ar.L_min || position<ar.MP_min || position>l-ar.MP_end { refuse("invalid","MP is outside the catalogue position range"); }
            continue;
        }
        refuse("invalid","Unsupported alteration for this family");
    }
    #{reverse: reverse, position: position, bracket: bracket}
}

fn resolve(fields) {
    let code = fields.raw; code.trim(); code = code.to_upper(); let a=code.split("-");

    if a.len()<9 { refuse("invalid", "Expected type-B-L-power-specification-ratio-belt-motor; voltage fields are unsupported"); }
    let o=table("options","0");
    if a[0]+"-"+a[1]!=o.type { refuse("invalid","Wrong family"); }
    if !(a[2] in o.widths.to_string().split("|")) { refuse("invalid","B is not a catalogue selection"); }
    let b=parse_int(a[2]); let l=parse_int(a[3]); let p=parse_int(a[4]);
    if l<o.L_min || l>o.L_max || l%o.L_step!=0 { refuse("invalid","L must be within the catalogue range in the published increment"); }
    if !(a[4] in o.powers.to_string().split("|")) { refuse("invalid","Unsupported motor power"); }
    if o.type=="E-CVGTE" && b>500 && l<=1000 { refuse("invalid","B above 500 requires L above 1000"); }
    if !(a[7] in ["H","S","D","J"]) { refuse("invalid","Unsupported belt"); }
    if a[5]=="NM" {
        if a[6]!="NH" || a[8]!="R" { refuse("invalid","NM requires NH and R"); }
    } else {
        if !(a[5] in ["SCM","INV"]) || !(a[8] in ["G","J"]) || a[6]=="NH" { refuse("invalid","Powered selection requires ratio and motor G or J"); }
        if a[5]=="INV" && p==6 { refuse("invalid","Induction motor is unavailable at 6W"); }
        if a[5]=="INV" && o.single==1 { refuse("invalid","Single track supports SCM or NM only"); }
        if !(a[6] in o.ratios.to_string().split("|")) { refuse("invalid","Unsupported reduction ratio for this power"); }
        if p==6 && parse_float(a[6])<12.5 { refuse("invalid","Unsupported reduction ratio for this power"); }
    }
    let cfg=if o.single==1 && b==20 { "1" } else { "0" };
    let ar=table("alterations","0");
    let alt=alterations(a, l, ar);
    let reverse=alt.reverse; let position=alt.position; let bracket=alt.bracket;
    let g=table("geometry",cfg);
    let dx=if position>0 { position.to_float() } else { l.to_float()/2.0 };
    let side = if reverse==1 { "-1" } else { "1" };
    let motor_on = if a[5]=="NM" { "0" } else { "1" };
    let belt_on = if a[7]=="J" { "0" } else { "1" };
    let ordering = "\""+code+"\"";
    // Chosen before the map literal: an if-expression inside it nests past the in-function depth limit.
    let drive_x = if position==0 { "length / 2" } else { `${dx} mm` };
    let parameters = #{length:`${l} mm`,spacing:`${b} mm`,drive_x:drive_x,side:side,motor_on:motor_on,belt_on:belt_on,bracket_on:bracket.to_string(),ordering:ordering};
    let properties = #{part_number:code,B:b,L:l,belt:a[7],geometry:cfg,description:code+"; catalogue frame and pulley envelopes; belt, drive, housings, grooves, beams, supports and hardware (appearance, approximate)."};
    #{configuration:cfg, parameters:parameters, properties:properties}
}

fn fields(configuration, parameters) { let raw = parameters.ordering.to_string(); raw.replace("\"", ""); #{raw:raw} }

fn alteration_key(token) { if token.starts_with("MP") { "MP" } else { token } }
