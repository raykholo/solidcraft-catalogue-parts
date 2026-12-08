// All geometry inputs come from exported catalogue tables.
fn g(value) {
    let v=value.to_float();
    if v==v.floor() { v.to_int().to_string() } else { v.to_string() }
}
fn decimal(s) {
    if s.len()==0 { return false; }
    let dots=0; let digits=0;
    for i in 0..s.len() {
        let c=s.sub_string(i,1);
        if c=="." { dots+=1; } else if "0123456789".contains(c) { digits+=1; } else { return false; }
    }
    dots<=1 && digits>0 && !s.starts_with(".") && !s.ends_with(".")
}
fn resolve(fields) {
    let family="outer-ring-spacer";
    let key=""; let raw=""; let length=5.0;
    if "raw" in fields {
        raw=fields.raw.to_upper();key=raw;
        if family=="outer-ring-spacer" {
            let chunks=raw.split("-");
            let valid_chunks=valid_chunks(chunks); if !valid_chunks { return refuse("invalid", "Unsupported ordering code or option"); }
            key=chunks[0];key+="-";key+=chunks[1];length=parse_float(chunks[2]);
        }
    } else if family=="lock-nut" {
        key=fields.type+fields.size;raw=key;
    } else if family=="shaft-screw" {
        key=fields.type;key+=g(fields.diameter);key+="-";key+=g(fields.length);raw=key;
    } else {
        let variant=if "variant" in fields { fields.variant } else { "" };
        key=fields.type+g(fields.diameter)+variant;length=fields.length.to_float();
        raw=key+"-"+g(length);
    }
    let row=table("sizes",key);
    if row==() { return refuse("invalid", "Unsupported ordering code or option"); }
    let parameters=#{};
    if family=="outer-ring-spacer" {
        if length<row.Lmin || length>row.Lmax || (length/row.Lstep-(length/row.Lstep).round()).abs()>0.0000001 {
            return refuse("invalid", "Length must be in the catalogue range in 0.1 mm increments");
        }
        raw=key+"-"+g(length);parameters.L=g(length)+" mm";
    }
    #{configuration:key, parameters:parameters, properties:#{part_number:raw, description:raw+row.description_tail, material:row.material+"; "+row.surface}}
}
fn fields(configuration, parameters) {
    let row=table("sizes",configuration);
    if row==() { return refuse("invalid", "Unsupported ordering code or option"); }
    let family="outer-ring-spacer";
    if family=="lock-nut" { return #{type:row.type,size:configuration.sub_string(row.type.len())}; }
    if family=="shaft-screw" {
        let bits=configuration.sub_string(row.type.len()).split("-");
        return #{type:row.type,diameter:parse_int(bits[0]),length:parse_int(bits[1])};
    }
    let size=configuration.sub_string(row.type.len());
    let variant=if size.ends_with("A") { "A" } else { "" };
    let number=if variant=="A" { size.sub_string(0,size.len()-1) } else { size };
    let length=0.0; if "L" in parameters { let parts=parameters.L.to_string().split(" "); length=parse_float(parts[0]); } else {length=row.L.to_float();}
    let result=#{type:row.type,diameter:parse_int(number),length:length};
    if variant=="A" { result.variant=variant; }
    result
}

fn no_match(raw) { "Unsupported ordering code or option" }

fn valid_chunks(chunks) { if chunks.len()!=3 {return false;} decimal(chunks[2]) }
