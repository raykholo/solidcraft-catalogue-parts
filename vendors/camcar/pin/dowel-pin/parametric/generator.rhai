fn number(s) {
    let parts=s.split("-");
    if parts.len()==2 { return number(parts[0])+number(parts[1]); }
    let parts=s.split("/");
    if parts.len()==2 { return parts[0].parse_float()/parts[1].parse_float(); }
    s.parse_float()
}
fn g(n) { if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn normalize(s) {
    s=s.to_lower();
    s.replace(" ", "");
    s.replace("\"", "");
    s.replace("#", "");
    s.replace("–", "-");
    s
}
fn resolve(fields) {
    let raw=fields.raw;
    let key=normalize(raw);
    key.replace("torx-plus", "torxplus");
    let original=key;
    key=alias(key);
    let pieces=key.split(":");
    if (pieces.len()==6 && pieces[0]=="ss") || (pieces.len()==4 && pieces[0]=="dp") {
        let at=if pieces[0]=="ss" {1} else {2};
        let size_text=pieces[at]; let size_key=g(number(size_text)); let size=table("sizes",size_key);
        if size!=() { pieces[at]=size.size; }
        let n=number(pieces[pieces.len()-1]);
        if pieces[0]=="ss" {
            if n!=n.floor() && n>6.0 { return refuse("invalid","Length is not a page 33 standard increment"); }
            let rounded=(n*100.0+0.5).floor()/100.0;
            if !valid_length(n,rounded) {
                return refuse("invalid","Length must be an inch decimal or fraction");
            }
            pieces[pieces.len()-1]=g(rounded);
        } else { pieces[pieces.len()-1]=g(n); }
        key="";
        for i in 0..pieces.len() { if i>0 {key+=":";} key+=pieces[i]; }
    }
    let bad=table("rejects",original);
    if bad!=() { return refuse("invalid",bad.message); }
    let row=table("configs",key);
    let delta=0.0;
    let slope=();
    if row==() && key.starts_with("ss:") {
        let long=long_config(key,row,slope,delta);row=long.row;slope=long.slope;delta=long.delta;
    }
    if row==() { return refuse("invalid","No catalogue configuration for this code"); }
    let parameters=#{};
    for k in row.keys() {
        let v=row[k];
        if k.starts_with("v") {
            let value=v.to_float();
            if slope!=() { value+=delta*slope[k].to_float(); }
            parameters[k]=value.to_string()+" mm";
        }
    }
    if row.contains("thread") { parameters["thread"]=row["thread"]; }
    #{configuration:row.configuration,parameters:parameters,properties:#{part_number:raw}}
}

fn alias(key) {
    if key.starts_with("pin,hardenedgroundmachinedowel-") {
        key=pin_alias(key);
    } else if key.contains("socketsetscrew,") {
        key=screw_alias(key);
    }
key
}

fn valid_length(n,rounded) { let tick=n*32.0; let fraction=n>=0.125 && n<=1.0 && tick==tick.floor(); n==rounded || fraction }

fn long_stem(pieces) {let stem=pieces[0]; for i in 1..5 {stem+=":";stem+=pieces[i];} stem}

fn long_config(key,row,slope,delta) {
        let pieces=key.split(":");
        if pieces.len()==6 {
            let n=pieces[5].parse_float();
            if n>6.0 && n==n.floor() {
                let stem=long_stem(pieces);
                slope=table("long",stem);
                if slope!=() { let long_key=stem+":7";row=table("configs",long_key);delta=n-7.0; }
            }
        }
#{row:row,slope:slope,delta:delta}
}

fn pin_alias(key) {
        let tail=key.split("series,");
        if tail.len()==2 {
            let series=if tail[0].ends_with("standard") {"standard"} else {"oversize"};
            let dimension_text=tail[1].split(",steel"); let dims=dimension_text[0].split("x");
            if dims.len()==2 {key="dp:";key+=series;key+=":";key+=dims[0];key+=":";key+=dims[1];}
        }
key
}

fn screw_alias(key) {
        let sides=key.split("socketsetscrew,");
        let prefix=sides[0].split("x");
        if prefix.len()==2 {
            let series=if prefix[1].contains("unc") {"unc"} else {"unf"};
            let tail=prefix[1].split(series);
            if tail.len()==2 {
                let point=sides[1]; point.replace("point","");
                if point=="halfdog" {point="half-dog";}
                if point=="externalknurledcup" {point="external-knurled-cup";}
                if point=="internalknurledcup" {point="internal-knurled-cup";}
                // TPI-bearing catalogue aliases are exported explicitly and validated by table membership.
                if !prefix[0].contains("-") {key="ss:";key+=prefix[0];key+=":";key+=series;key+=":";key+=point;key+=":";key+=tail[1];key+=":";key+=tail[0];}
            }
        }
key
}
