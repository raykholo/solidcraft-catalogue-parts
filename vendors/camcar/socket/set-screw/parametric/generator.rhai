fn number(s) {
    let parts=s.split("-");
    if parts.len()==2 { return number(parts[0])+number(parts[1]); }
    let parts=s.split("/");
    if parts.len()==2 { return parts[0].parse_float()/parts[1].parse_float(); }
    s.parse_float()
}
fn g(n) { if n==n.floor() { n.to_int().to_string() } else { n.to_string() } }
fn normalize(s) { s.to_lower().replace(" ", "").replace("\"", "").replace("#", "").replace("–", "-") }
fn resolve(fields) {
    let raw=fields.raw;
    let key=normalize(raw).replace("torx-plus", "torxplus");
    let original=key;
    if key.starts_with("pin,hardenedgroundmachinedowel-") {
        let tail=key.split("series,");
        if tail.len()==2 {
            let series=if tail[0].ends_with("standard") {"standard"} else {"oversize"};
            let dims=tail[1].split(",steel")[0].split("x");
            if dims.len()==2 {key="dp:"+series+":"+dims[0]+":"+dims[1];}
        }
    } else if key.contains("socketsetscrew,") {
        let sides=key.split("socketsetscrew,");
        let prefix=sides[0].split("x");
        if prefix.len()==2 {
            let series=if prefix[1].contains("unc") {"unc"} else {"unf"};
            let tail=prefix[1].split(series);
            if tail.len()==2 {
                let point=sides[1].replace("point","");
                if point=="halfdog" {point="half-dog";}
                if point=="externalknurledcup" {point="external-knurled-cup";}
                if point=="internalknurledcup" {point="internal-knurled-cup";}
                // TPI-bearing catalogue aliases are exported explicitly and validated by table membership.
                if !prefix[0].contains("-") {key="ss:"+prefix[0]+":"+series+":"+point+":"+tail[1]+":"+tail[0];}
            }
        }
    }
    let pieces=key.split(":");
    if (pieces.len()==6 && pieces[0]=="ss") || (pieces.len()==4 && pieces[0]=="dp") {
        let at=if pieces[0]=="ss" {1} else {2};
        let size=table("sizes",g(number(pieces[at])));
        if size!=() { pieces[at]=size.size; }
        let n=number(pieces[pieces.len()-1]);
        if pieces[0]=="ss" {
            if n!=n.floor() && n>6.0 { return refuse("invalid","Length is not a page 33 standard increment"); }
            let rounded=(n*100.0+0.5).floor()/100.0;
            if n!=rounded && !(n>=0.125 && n<=1.0 && n*32.0==(n*32.0).floor()) {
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
        let pieces=key.split(":");
        if pieces.len()==6 {
            let n=pieces[5].parse_float();
            if n>6.0 && n==n.floor() {
                let stem=pieces[0]+":"+pieces[1]+":"+pieces[2]+":"+pieces[3]+":"+pieces[4];
                slope=table("long",stem);
                if slope!=() { row=table("configs",stem+":7");delta=n-7.0; }
            }
        }
    }
    if row==() { return refuse("invalid","No catalogue configuration for this code"); }
    let parameters=#{};
    for (k,v) in row {
        if k.starts_with("v") {
            let value=v.to_float();
            if slope!=() { value+=delta*slope[k].to_float(); }
            parameters[k]=value.to_string()+" mm";
        }
    }
    if row.contains("thread") { parameters.thread=row.thread; }
    #{configuration:row.configuration,parameters:parameters,properties:#{part_number:raw}}
}
