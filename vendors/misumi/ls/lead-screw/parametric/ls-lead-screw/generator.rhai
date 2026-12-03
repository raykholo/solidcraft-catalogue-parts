// Independent catalogue resolver. Geometry is supplied by the editable .sc model.
fn reject() { refuse("invalid", "Expected a catalogue lead screw or flanged nut; unsupported options or dimensions"); }
fn g(x) { let f=x.to_float(); if f==f.floor() { f.to_int().to_string() } else { f.to_string() } }
fn has(a,k) { a.contains(k) }
fn offered(row,value) { row.to_string().split("|").contains(g(value)) }
fn segment(p,n,d,l,x) { p[n]=1; p[n+"_d"]=d; p[n+"_l"]=l; p[n+"_x"]=x; p }
fn finish(code,d,p,segments,shape,keyway,support,bearing,material) {
    let values=#{};
    for k in p.keys() {
        if !["main_l","right_inner_x","right_outer_x","key_x","key"].contains(k) { values[k]=g(p[k])+" mm"; }
    }
    // Switches are dimensionless. Other numeric inputs are lengths.
    for k in ["left_outer","left_inner","right_inner","right_outer","collar","flange","square","flat","bore","key","key_round","groove","h0","h1","h2","h3"] { values[k]=g(p[k]); }
    let prefix="";
    for ch in code.chars() { if ch>='0' && ch<='9' {break;} prefix+=ch; }
    values.order_type=prefix;
    let desc="MISUMI Economy lead screw "+code+"; pitch "+g(d.pitch)+" mm. Thread form (appearance, approximate); nominal cylindrical envelope. End chamfers and reliefs (appearance, approximate) omitted.";
    #{configuration:"model",parameters:values,properties:#{part_number:code,description:desc,material:material,
        d:d,segments:segments,shape:shape,keyway:keyway,support:support,bearing:bearing}}
}
// One option token <LABEL><digits> (S20, Q7) into o. Kept out of resolve(): the generator profile allows 16 levels of
// expression nesting inside a function.
fn option_token(o,token) {
    let label="";let digits="";
    for ch in token.chars() {
        if ch>='0' && ch<='9' {digits+=ch;continue;}
        if ch<'A' || ch>'Z' || digits!="" {reject();}
        label+=ch;
    }
    if label=="" || digits=="" || o.contains(label) {reject();}
    o[label]=parse_int(digits);
    o
}
// An end length (F, T, S) is at least min_length and at most its diameter's factor (o[of]) times that diameter.
fn check_length(o,r,k,of) {
    if !o.contains(k) { return; }
    let size=o[of];let factor=if size<=r.small_limit{r.small_factor}else{r.large_factor};
    if o[k]<r.min_length || o[k]>size*factor {reject();}
}
// The option tail -S20-Q7... as a map of label to number.
fn options(tail) {
    let o=#{};
    if tail=="" { return o; }
    if !tail.starts_with("-") { reject(); }
    for token in tail.sub_string(1).split("-") { o=option_token(o,token); }
    o
}
fn resolve(fields) {
    if fields.contains("raw") { reject(); }
    let code=code_template(fields).to_upper();
    let p=table("defaults","model"); p.remove("id");
    p.key=0;
    for n in ["left_outer","left_inner","right_inner","right_outer","collar","flange","square","flat","bore","key_round","groove","h0","h1","h2","h3"] { p[n]=0; }
    let d=(); let seg=[]; let shape=""; let kw=#{}; let sup=#{}; let bearing=0; let material="Copper alloy";
    if fields.contains("nut") {
        let typ=fields.nut;
        let key=typ.sub_string(5,typ.len()-7);
        let spec=table("nut_shapes",key);
        if spec==() || fields.d<spec.min_d { reject(); }
        d=table("nuts",spec.family+"-"+g(fields.d)); if d==() { reject(); }
        d.angles=spec.angles; shape=spec.shape;
        p.L=d.L; p.main_d=d.D;p.main_l=d.L-d.T;p.main_x=d.T;
        p.flange=if shape!="C" {1}else{0}; p.square=if shape=="C"{1}else{0};
        p.flat=if ["N","G"].contains(shape){1}else{0};
        p.flange_d=d.D1;p.flange_t=d.T;
        let fallback=table("nuts","standard-14");
        p.square_side=if shape=="C"{d.W1}else{d.D1.to_float()*fallback.W1.to_float()/fallback.D1.to_float()};p.flat_w=if shape=="N"{d.D}else{d.W};
        p.bore=1;p.bore_d=d.d;p.hole_d=d.K;
        let i=0;
        for a in spec.angles.to_string().split("|") {
            let angle=parse_float(a)*3.141592653589793/180.0;
            p["h"+i]=1;p["h"+i+"_y"]=d.PCD/2.0*cos(angle);p["h"+i+"_z"]=d.PCD/2.0*sin(angle);i+=1;
        }
        seg=[[d.D1,d.T],[d.D,d.L-d.T]];
        return finish(code,d,p,seg,shape,kw,sup,bearing,material);
    }
    let tr=table("types",fields.type);d=table("shafts",g(fields.d));
    if tr==() || d==() { reject(); }
    material=tr.material;
    let kind=tr.kind;let L=fields.length;p.L=L;
    let lo=if kind=="straight"{d.min_L}else{d.step_min_L};let hi=if kind=="straight"{d.max_L}else{d.step_max_L};
    if L<lo || L>hi { reject(); }
    let o=options(if fields.contains("opts"){fields.opts}else{""});
    let r=table("rules","stepped");
    if kind=="support" {
        if o.keys().len()!=1 || !o.contains("S") {reject();}
        sup=table("support",g(fields.d));if sup==() {reject();}
        if o.S<r.min_length || o.S>sup.S_max {reject();}
        let main=L-sup.F-sup.T-o.S;if main<sup.min_thread {reject();}
        p.main_d=fields.d;p.main_l=main;p.main_x=sup.F;
        p=segment(p,"left_inner",sup.R,sup.F,0);
        p=segment(p,"right_inner",sup.Q,sup.T,sup.F+main);
        p=segment(p,"right_outer",sup.E,o.S,L-o.S);
        p.groove=1;p.groove_x=sup.F-sup.B-sup.groove_w;p.groove_w=sup.groove_w;p.groove_d=sup.groove_d;
        if sup.collar_d>0 {p.collar=1;p.collar_d=sup.collar_d;p.collar_l=sup.collar_l;}
        seg=[[sup.R,sup.F],[fields.d,main],[sup.Q,sup.T],[sup.E,o.S]];
        return finish(code,d,p,seg,shape,kw,sup,bearing,material);
    }
    let keyed=["V","B","D"].contains(kind);
    let base=if kind=="V"{"W"}else if kind=="B"{"A"}else if kind=="D"{"C"}else{kind};
    let required=switch base {"straight"=>"", "A"=>"SQ", "W"=>"FVSQ", "K"=>"FRTQSE", "C"=>"TQSE", "X"=>"FVTGQSE", _=>{reject();""}};
    if keyed {required+="CJ";}if kind=="D"{required+="B";}
    if o.keys().len()!=required.len(){reject();}
    for ch in required.chars(){if !o.contains(ch.to_string()){reject();}}
    if (["K","C","X"].contains(base) || keyed) && d.double_ends==0 {reject();}
    let allowed=if keyed || ["K","C","X"].contains(base){d.double_ends}else{d.ends};
    for k in ["Q","R","V"] {
        if !o.contains(k){continue;}
        if k=="V" && base=="X" {
            if o.V<o.Q*r.end_min_fraction || o.V>o.Q-r.end_max_offset {reject();}
        }else if !offered(allowed,o[k]){reject();}
    }
    if keyed && fields.d==12 && o.Q==6 {reject();}
    if o.contains("E") {
        let offset=if kind=="D"{r.key_E_offset}else{r.end_max_offset};
        if o.E<o.Q*r.end_min_fraction || o.E>o.Q-offset {reject();}
        if kind=="D" && o.E<r.key_E_min {reject();}
    }
    if o.contains("G") && o.G<r.min_length {reject();}
    let f_of=if base=="K"{"R"}else{"V"};let s_of=if o.contains("E"){"E"}else{"Q"};
    for pair in [["F",f_of],["T","Q"],["S",s_of]] { check_length(o,r,pair[0],pair[1]); }
    let left=[];let right=[];
    if base=="W"{left=[[o.V,o.F]];right=[[o.Q,o.S]];}
    if base=="A"{right=[[o.Q,o.S]];}
    if base=="K"{left=[[o.R,o.F]];right=[[o.Q,o.T],[o.E,o.S]];}
    if base=="C"{right=[[o.Q,o.T],[o.E,o.S]];}
    if base=="X"{left=[[o.V,o.F],[o.Q,o.G]];right=[[o.Q,o.T],[o.E,o.S]];}
    let main=L;let x=0;
    for s in left {main-=s[1];x+=s[1];}for s in right {main-=s[1];}
    if main<=0 {reject();}p.main_d=fields.d;p.main_l=main;p.main_x=x;
    if left.len()==1 {p=segment(p,"left_inner",left[0][0],left[0][1],0);}
    if left.len()==2 {p=segment(p,"left_outer",left[0][0],left[0][1],0);p=segment(p,"left_inner",left[1][0],left[1][1],left[0][1]);}
    x+=main;
    if right.len()>0 {p=segment(p,"right_inner",right[0][0],right[0][1],x);x+=right[0][1];}
    if right.len()>1 {p=segment(p,"right_outer",right[1][0],right[1][1],x);}
    seg=left;seg.push([fields.d,main]);for s in right{seg.push(s);}
    if keyed {
        let dia=if kind=="D"{o.E}else{o.Q};kw=table("keyways",g(dia));if kw==(){reject();}
        if o.C<=kw.width || o.C>r.key_max || (o.J!=0 && o.J<r.key_end_gap) || o.S-o.C-o.J<r.key_gap {reject();}
        kw.C=o.C;kw.J=o.J;p.key=1;p.key_x=L-o.J-o.C;p.key_j=o.J;p.key_c=o.C;p.key_w=kw.width;p.key_z=dia/2.0-kw.depth;p.key_round=if o.J>0{1}else{0};
    }
    if o.contains("B") {bearing=o.B;p.bearing_length=bearing;}
    if bearing>0 && (![8,10,12,14,15,17].contains(o.Q) || bearing<r.bearing_min || bearing>o.Q*r.bearing_factor || bearing>o.T-r.bearing_gap) {reject();}
    finish(code,d,p,seg,shape,kw,sup,bearing,material)
}
fn n(p,k) { parse_float(p[k].to_string().split(" ")[0]) }
fn fields(configuration,p) {
    let typ=p.order_type;
    if n(p,"bore")>0 {return #{nut:typ,d:n(p,"bore_d").to_int()};}
    let tr=table("types",typ);if tr==(){reject();}
    let k=tr.kind;let opts="";
    let pairs=[];
    if k=="support" {pairs=[["S","right_outer_l"]];}
    if ["W","V"].contains(k) {pairs=[["F","left_inner_l"],["V","left_inner_d"],["S","right_inner_l"],["Q","right_inner_d"]];}
    if ["A","B"].contains(k) {pairs=[["S","right_inner_l"],["Q","right_inner_d"]];}
    if k=="K" {pairs=[["F","left_inner_l"],["R","left_inner_d"],["T","right_inner_l"],["Q","right_inner_d"],["S","right_outer_l"],["E","right_outer_d"]];}
    if ["C","D"].contains(k) {pairs=[["T","right_inner_l"],["Q","right_inner_d"],["S","right_outer_l"],["E","right_outer_d"]];}
    if k=="X" {pairs=[["F","left_outer_l"],["V","left_outer_d"],["T","right_inner_l"],["G","left_inner_l"],["Q","right_inner_d"],["S","right_outer_l"],["E","right_outer_d"]];}
    if ["V","B","D"].contains(k) {pairs.push(["C","key_c"]);pairs.push(["J","key_j"]);}
    if k=="D" {pairs.push(["B","bearing_length"]);}
    for pair in pairs {opts+="-"+pair[0]+g(n(p,pair[1]));}
    #{type:typ,d:n(p,"main_d").to_int(),length:n(p,"L").to_int(),opts:opts}
}
fn no_match(raw) { reject(); }
