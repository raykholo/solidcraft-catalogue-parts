fn number(s) {
    let p=s.split("-");
    if p.len()==2 {return number(p[0])+number(p[1]);}
    let p=s.split("/");
    if p.len()==2 {return p[0].parse_float()/p[1].parse_float();}
    s.parse_float()
}
fn normalize(s) {
    s=s.to_lower();
    s.replace(" ", "");
    s.replace("\"", "");
    s.replace("#", "");
    s.replace("–", "-");
    s
}
fn resolve(fields) {
    let key=normalize(fields.raw);
    key.replace("torx-plus","torxplus");
    let bad=table("rejects",key);
    if bad!=() {return refuse("invalid",bad.message);}
    let tpi="";
    if key.contains("socketsetscrew,") {
        let sides=key.split("socketsetscrew,");
        let prefix=sides[0].split("x");
        if prefix.len()!=2 {return refuse("invalid","Expected catalogue designation");}
        let series=if prefix[1].contains("unc") {"unc"} else {"unf"};
        let tail=prefix[1].split(series);
        if tail.len()!=2 {return refuse("invalid","Expected thread series");}
        let size=prefix[0].split("-");
        if size.len()==2 {tpi=size[1];}
        let point=sides[1];
        point.replace("point","");
        point.replace("halfdog","half-dog");
        point.replace("externalknurledcup","external-knurled-cup");
        point.replace("internalknurledcup","internal-knurled-cup");
        key="ss:";key+=size[0];key+=":";key+=series;key+=":";key+=point;key+=":";key+=tail[1];key+=":";key+=tail[0];
    }
    let p=key.split(":");
    if p.len()!=6 || p[0]!="ss" {return refuse("invalid","Expected SS:size:series:point:drive:length");}
    let row=table("sizes",p[1]+":"+p[2]);
    if row==() {return refuse("invalid","No catalogue dimensions for this thread size");}
    if tpi!="" && number(tpi)!=row.tpi.to_float() {return refuse("invalid","Thread TPI conflicts with Table I-1");}
    let points=["cup","flat","cone","oval","half-dog","external-knurled-cup","internal-knurled-cup"];
    let point=points.index_of(p[3]);
    let drive=["hex","torxplus"].index_of(p[4]);
    if point<0 || drive<0 {return refuse("invalid","Unknown point or drive");}
    if drive==1 && row.drive=="–" {return refuse("invalid","No TORX PLUS recess dimensions for this size in Table I-24");}
    let n=number(p[5]);
    let nominal=(n*100.0+0.5).floor()/100.0;
    if n!=nominal && !(n>=0.125 && n<=1.0 && n*32.0==(n*32.0).floor()) {return refuse("invalid","Length must be an inch decimal or fraction");}
    if !standard_lengths().contains(nominal) && !(nominal>6.0 && nominal==nominal.floor()) {return refuse("invalid","Length is not a page 33 standard increment");}
    let rules=rules_map();
    let radius=row.diameter.to_float()*25.4/2.0;
    let length=nominal*25.4;
    let pitch=25.4/row.tpi.to_float();
    let angle=if nominal>=row.pt_cone_threshold.to_float() {rules.cone_long_angle} else {rules.cone_short_angle};
    let tip=row.cup_max.to_float()*25.4/2.0;
    let dog=row.pt_dog_max.to_float()*25.4/2.0;
    let dog_length=row.pt_dog_length_min.to_float()*25.4;
    let oval=row.oval_radius.to_float()*25.4;
    let optimum=if point==3 {row.pt_oval_optimum} else if point==2 || point==4 {row.pt_cone_optimum} else {row.pt_cup_optimum};
    let depth=if drive==0 {row.hex_depth.to_float()} else {row.engagement.to_float()};
    depth*=25.4;
    if nominal<optimum.to_float() {depth=min(depth,length*rules.short_socket_fraction);}
    let socket=if drive==0 {row.hex.to_float()*25.4} else {row.recess.to_float()*25.4};
    let required=0.0;
    if point==2 {required=radius/(angle*3.141592653589793/360.0).tan();}
    if point==3 {required=oval-(oval*oval-radius*radius).sqrt();}
    if point==4 {required=dog_length+min(radius-dog,(length-dog_length)/4.0);}
    if required+depth>=length {return refuse("invalid","Catalogue point and socket dimensions do not fit this length; dimensional tables do not imply availability");}
    let parameters=coordinates(radius,length,tip,dog,dog_length,oval,angle,depth,socket,min(pitch*rules.chamfer_pitch_fraction,length/8.0),tip*rules.cup_depth_fraction,pitch);
    parameters["thread"]=row["thread"];
    parameters.point=if point>=5 {"0"} else {point.to_string()};
    parameters.drive=drive.to_string();parameters.knurl=point.to_string();
    #{configuration:row.configuration,parameters:parameters,properties:#{part_number:fields.raw}}
}
// build.py fills these two from the Python catalogue model when it packages the script.
fn standard_lengths() { [] }
fn rules_map() { #{} }
