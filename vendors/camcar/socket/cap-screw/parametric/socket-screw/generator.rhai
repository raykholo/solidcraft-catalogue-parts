// Catalogue-only resolver. All geometry values are generated from cited CSV rows.
fn g(x) { let v=x.to_float(); if v==v.floor() { v.to_int().to_string() } else { v.to_string() } }
fn expected() { table("meta","expected","value") }
fn no_match(raw) { expected() }
fn fail(msg) { return refuse("invalid",msg); }
fn number(s) {
    if s=="" { fail("Expected a positive inch fraction or decimal"); }
    for i in 0..s.len() { if !"0123456789./-".contains(s.sub_string(i,1)) { fail("Expected a positive inch fraction or decimal"); } }
    let mixed=s.split("-");
    if mixed.len()==2 { return number(mixed[0])+number(mixed[1]); }
    if mixed.len()>2 { fail("Expected a positive inch fraction or decimal"); }
    let parts=s.split("/");
    if parts.len()==2 {
        let den=parse_float(parts[1]); if den==0.0 { fail("Expected a positive inch fraction or decimal"); }
        return parse_float(parts[0])/den;
    }
    if parts.len()>2 { fail("Expected a positive inch fraction or decimal"); }
    parse_float(s)
}
fn gcd(a,b) { while b!=0 { let t=a%b; a=b; b=t; } a }
fn resolve(fields) {
    let raw=fields.raw; let code=raw.to_upper(); code.trim();
    let prefix=table("meta","prefix","value"); let shoulder=prefix=="CS";
    let size="";let series="UNC";let length="";let drive="";let mat="";let zinc=false;
    if code.starts_with(prefix+":") {
        let t=code.split(":");
        if (t.len()!=6 && t.len()!=7) || (t.len()==7 && t[6]!="ZINC") { fail(expected()); }
        size=t[1];series=t[2];length=t[3];drive=t[4];mat=t[5];zinc=t.len()==7;
    } else {
        let halves=code.split(" X "); if halves.len()!=2 { fail(expected()); }
        size=halves[0]; if size.starts_with("#") { size="N"+size.sub_string(1); }
        let words=halves[1].split(" "); if words.len()<5 { fail(expected()); } length=words[0];
        let dr="HEX"; if halves[1].contains(" TORX PLUS DRIVE ") { dr="IP"; }
        drive=dr;
        let marker=" HEX ";if drive=="IP" { marker=" TORX PLUS DRIVE "; }
        let rest=halves[1].split(marker);if rest.len()!=2 { fail(expected()); }
        let name=table("meta","product","value").to_upper();
        let suffix=rest[1].split(",");if suffix.len()!=2 || suffix[0]!=name { fail(expected()); }
        let material=suffix[1];material.trim();
        zinc=material.ends_with(" ZINC PLATED");if zinc { material=material.sub_string(0,material.len()-12); }
        if material=="ALLOY STEEL" { mat="ALLOY"; }
        else if material=="STAINLESS STEEL" || material=="302 STAINLESS STEEL" { mat="SS"; }
        else { fail(expected()); }
        if table("head",size)==() && size.contains("-") {
            let parts=size.split("-");let ts=parts[0];
            if parts.len()==3 { ts=parts[0];ts+="-";ts+=parts[1]; }
            ts=normalize_size(ts);
            let tpi=parts[parts.len()-1];
            let threadsize=thread_size(ts,shoulder);
            let t=table("tpi_index",threadsize+"|"+tpi);
            if t==() { fail("Thread designation is not published for this size"); }
            size=ts;series=t.series;
        }
    }
    let h=table("head",size);
    if h==() && size.starts_with("N") { fail("Nominal size is not in the catalogue table"); }
    if h==() {
        let d=table("nominals",g(number(size)));if d!=() { size=d.size;h=table("head",size); }
    }
    if h==() { fail("Nominal size is not in the catalogue table"); }
    let ts=size; if shoulder { ts=table("neck_index",size,"thread_size"); }
    if table("thread_index",ts+"|"+series)==() || (shoulder && series!="UNC") { fail("Thread designation is not published for this size"); }
    if (drive!="HEX" && drive!="IP") || (drive=="IP" && (h.drive==() || h.drive=="")) { fail("Drive dimensions are not published for this size"); }
    if table("material_index",size+"|"+mat)==() { fail("Material is not published for this size"); }
    if zinc && (shoulder || mat!="ALLOY") { fail("Zinc plating option is supported only for alloy cap screws"); }
    let L=number(length); let tick=(L*16.0).round().to_int();
    let ok=(L>0.0 && (L*16.0-tick.to_float()).abs()<0.00000001);
    if shoulder {
        ok=ok && ((tick>=4 && tick<=12 && tick%2==0) || (tick>12 && tick<=80 && tick%4==0) || (tick>80 && tick%8==0));
    }
    let key=size;key+="|";key+=series;key+="|";key+=drive;
    if !shoulder { key+="|"+tick.to_string(); }
    let row=table("catalog",key);
    if !ok || row==() { fail("Length is not on the catalogue standard-length increments"); }
    let parameters=#{};
    let material=table("material_index",size+"|"+mat,"material");
    let surface=table("finish",if zinc { "ZINC" } else { "PLAIN" },"surface");
    if shoulder { parameters.length=g(L*25.4)+" mm"; }
    let divisor=gcd(tick,16);let frac=(tick/divisor).to_string()+"/"+(16/divisor).to_string();
    let dr=if drive=="HEX" { "Hex" } else { "TORX PLUS Drive" };
    let t=table("thread_index",ts+"|"+series);
    let desc=dr;desc+=" ";desc+=table("meta","product","value");desc+="; "+size+"; "+t.designation+"; "+frac+" in; "+material+"; "+surface;
    #{configuration:row.configuration,parameters:parameters,properties:#{part_number:raw,description:desc,material:material,surface:surface,size:size,series:series,drive:drive,mat:mat,zinc:zinc,length:L}}
}
fn fields(configuration,parameters) {
    // An inverse uses canonical compact ordering; length is retained by the caller's fields for round-trips.
    let parts=configuration.split("|");let prefix=table("meta","prefix","value");
    let l="0.75";
    if prefix=="CC" { l=g(parse_float(parts[3])/16.0); }
    else if parameters.length!=() { let length_parts=parameters.length.split(" "); l=g(parse_float(length_parts[0])/25.4); }
    let raw=prefix+":";raw+=parts[0];raw+=":";raw+=parts[1];raw+=":";raw+=l;raw+=":";raw+=parts[2];raw+=":ALLOY"; #{raw:raw}
}

fn normalize_size(ts) { if table("head",ts)==() && !ts.starts_with("N") { let key=g(number(ts)); let row=table("nominals",key); if row!=() {return row.size;} } ts }

fn thread_size(ts,shoulder) { if shoulder {let row=table("neck_index",ts); if row!=() {return row.thread_size;}} ts }
