// Ordering resolver; dimensions and selections come only from tables.
fn fail() { refuse("invalid", "No catalogue row for this code; unsupported sizes and options are refused") }
fn digits(s) {
    if s.len()==0 { return false; }
    for c in s.chars() { if !"0123456789".contains(c.to_string()) { return false; } }
    true
}
fn g(n) { if n.to_float()==n.to_float().floor() { n.to_int().to_string() } else { n.to_string() } }
fn integer(s) {
    if s.len()>6 || !digits(s) { return (); }
    let n=parse_int(s);
    if g(n)!=s { return (); }
    n
}
fn joined(a,sep) {
    let out="";
    for i in 0..a.len() { if i>0 { out+=sep; } out+=a[i]; }
    out
}
fn describe(c) { "MISUMI Economy "+c+". Catalogue nominal geometry; balls, internals and undimensioned details (appearance, approximate)." }
fn resolve(f) {
    let code=f.raw; code.trim(); code=code.to_upper();let family="sprocket-roller";
    let key=code;let words=code.split("-");let length=();let options=[];
    if family=="placon-roller" {
        if words.len()<3 { return fail(); }
        let last=words.pop();length=integer(last);
        if length==() { return fail(); }
        key=joined(words,"-");
    }
    if family=="free-roller" || family=="sprocket-roller" {
        if words.len()<5 { return fail(); }
        length=integer(words[2]);
        if length==() { return fail(); }
        key=words[0]+"-"+words[1]+"-"+words[3]+"-"+words[4];
        for i in 5..words.len() { options.push(words[i]); }
    }
    let row=table("configs",key);
    if row==() { return fail(); }
    let params=#{};
    for name in row.keys() {
        if type_of(row[name])=="i64" || type_of(row[name])=="f64" { params[name]=row[name]; }
    }
    if length!=() {
        if length<row.min_length || length>row.max_length { return fail(); }
        params.length=length;
    }
    let seen=[];
    for option in options {
        if option in seen { return fail(); }
        seen.push(option);
        let head=option.sub_string(0,1);
        if (head=="F" || head=="T") && option.len()>1 {
            if family=="free-roller" && row.mode!="B" { return fail(); }
            let value=integer(option.sub_string(1));
            if value==() { return fail(); }
            if value<10 || value>6*row.d { return fail(); }
            if head=="F" {params.left=value;} else {params.right=value;}
        } else if (option=="SP" || option=="SH") && family=="sprocket-roller" {
            let stainless=row.type.ends_with("SS");
            if option=="SH" && !stainless {return fail();}
            params[option]=1;
        } else if (option=="ML" || option=="MR") && family=="free-roller" && row.mode!="C" {
            params[option]=1;
        } else { return fail(); }
    }
    // Overrides are expressions, not bare JSON numbers.
    for name in params.keys() {params[name]=g(params[name]);}
    let material=row.material;
    for flag in ["SP","SH"] {if params[flag]=="1" {material+=row[flag+"_text"];}}
    #{configuration:key,parameters:params,properties:#{part_number:code,description:describe(code),material:material,surface:""}}
}
fn fields(configuration,parameters) {
    // Round trips preserve the raw code saved by the host when available.
    if parameters.raw!=() { return #{raw:parameters.raw}; }
    let family="sprocket-roller";let code=configuration;
    if family=="placon-roller" {code+="-"+parameters.length;}
    if family=="free-roller" || family=="sprocket-roller" {
        let words=configuration.split("-");
        code=words[0]+"-"+words[1];
        code+="-"+parameters.length;
        code+="-"+words[2]+"-"+words[3];
        let row=table("configs",configuration);
        if parameters.left!=g(row.left) {code+="-F"+parameters.left;}
        if parameters.right!=g(row.right) {code+="-T"+parameters.right;}
        for opt in ["ML","MR","SP","SH"] {if parameters[opt]=="1" {code+="-"+opt;}}
    }
    #{raw:code}
}
fn no_match(raw) { fail() }
