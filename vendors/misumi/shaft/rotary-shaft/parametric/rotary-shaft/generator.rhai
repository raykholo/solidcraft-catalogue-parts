// Catalogue-only rotary-shaft resolver. Geometry is independent of the Python parser.
fn g(v) { let f=v.to_float(); if f==f.floor() {f.to_int().to_string()} else {f.to_string()} }
fn pn(k) {table("limits",k,"value").to_float()}
fn fail(s) {return refuse("invalid",s)}
fn row(t,k,cols) {let r=#{}; for c in cols.split("|") {r[c]=table(t,k,c);} r}
fn dim(d) {if table("dimensions",g(d))==() {fail("groove diameter has no published row");} row("dimensions",g(d),"D|groove_d|groove_m|key_b|key_t|flat_h|wrench_w|wrench_l|kwc_w|uc_d|uc_l")}
fn inc(v,s) {if (v/s-(v/s).round()).abs()>0.0000001 {fail("catalogue increment violated");}}
fn pair(o,a,b) {if (a in o)!=(b in o) {fail(a+" requires "+b);}}
fn token(s) {
 let i=0; while i<s.len() && "ABCDEFGHIJKLMNOPQRSTUVWXYZ".contains(s.sub_string(i,1)) {i+=1;}
 if i==0 {fail("invalid option token");}
 let k=s.sub_string(0,i);let v=();if i<s.len() {v=parse_float(s.sub_string(i));} [k,v]
}
fn groove(a,x,d,label) {let r=dim(d);a.push([x,r.groove_m,r.groove_d,d,label]);a}
fn slot(a,x,n,b,t,d,label,angle) {if n<=0 {fail("machining length must be positive");} a.push([x,n,b,t,d,label,angle]);a}
fn main_slot(a,x,n,b,t,d,label,angle,L) {if x<0 || x+n>L {fail("machining does not fit main section");} slot(a,x,n,b,t,d,label,angle)}
fn keyway(a,x,n,d,label) {let r=dim(d);if r.key_b==0 {fail("keyway diameter has no published row");} if n<r.key_b || n>pn("key_length_max") {fail("keyway length outside catalogue limits");} slot(a,x,n,r.key_b,r.key_t,d,label,0)}
fn resolve(fields) {
 let code=fields.raw; code.trim(); code=code.to_upper();let tokens=code.split("-");
 if tokens.len()<3 || tokens[0]!="E" {return fail("expected E-<type><D>-<L>[-options]");}
 let head=token(tokens[1]);let typ="E-"+head[0];let D=head[1];let L=parse_float(tokens[2]);
 let rk=typ+":"+g(D);
 if table("families",rk)==() {fail("type and diameter not in catalogue table");}
 // Missing lookup keys use the host's typed table refusal.
 let r=row("families",rk,"type|D|family|tolerance|tol_upper|tol_lower|Lmin|Lmax|step|required|material|surface|tap_choices|Ymax|Pmin|Gmin|Gmax|Pmax|end_min|Pspan|Pend|accessories|source|page|status");
 let d=dim(D);let fam=r.family;let o=#{};
 for i in 3..tokens.len() {let t=token(tokens[i]);if t[0]=="G" && "KFC" in o {t[0]="KG";}if t[0] in o {fail("duplicate option "+t[0]);}o[t[0]]=t[1];}
 let required=[];for k in r.required.to_string().split("|") {if k!="" {required.push(k);}}
 let groups=table("rules",fam,"groups").split(" ");let allowed=required;let parents=#{};
 for group in groups {let a=group.split(":");allowed.push(a[0]);for i in 1..a.len() {allowed.push(a[i]);parents[a[i]]=a[0];}}
 if fam=="tap" && "MD" in o {let rr=[];for k in required {rr.push(if k=="M" {"MD"} else {k});}required=rr;}
 if "M" in o && "MD" in o {fail("M and MD are mutually exclusive");}
 for k in o.keys() {if !(k in allowed) {fail("unsupported options: "+k);}if k=="LKC" {if o[k]!=() {fail("LKC takes no value");}} else if o[k]==() {fail(k+" requires a value");}}
 for k in required {if !(k in o) {fail("missing required options: "+k);}}
 if L<r.Lmin || L>r.Lmax {fail("L outside catalogue row range");}inc(L,r.step);
 for k in required {
  let fractional=k in ["M","N","MD"];
  if k in ["F","T","H","Z"] && fam in ["steps","double"] {fractional=true;}
  if k in ["F","T","H","Z","B","S","KA","A","P"] {
   if !(fam in ["tap","taps","steps","double"]) {fractional=true;}
  }
  let step=pn(if fractional {"fractional_step"} else {"integer_step"});
  inc(o[k],step);
 }
 for group in groups {let a=group.split(":");if !(a[0] in o) {continue;}for k in a {if !(k in o) {fail(a[0]+" requires "+k);}if k!="LKC" {let st=table("alterations",fam+":"+a[0],"step");inc(o[k],if k=="AG" {pn("angle_step")} else {st});}}}
 for k in parents.keys() {if !(k in o) || k in required {continue;}let found=false;for group in groups {let a=group.split(":");if a[0] in o && k in a {found=true;}}if !found {fail("orphan option "+k);}}
 let seg=[[0,L,D]];let grooves=[];let slots=[];let taps=[];let chamfers=[];
 if fam=="tap" || fam=="taps" {
  let ends=["M"];if fam=="taps" {ends.push("N");}
  let depthsum=0.0;
  for end in ends {let k=if end=="M" && "MD" in o {"MD"} else {end};let m=o[k];let choices=[];for a in r.tap_choices.to_string().split("|") {choices.push(parse_float(a));}if !(m in choices) {fail("thread not in catalogue selection");}if m==2.6 {fail("M2.6 pitch is not published; unsupported thread");}
   let deep=k=="MD";if deep && (m in [2,2.6,24,30] || m*pn("deep_clearance_factor")+pn("deep_clearance_add")>L) {fail("MD not applicable to size or length");}
   let depth=m*pn(if deep {"deep_factor"} else {"tap_factor"});depthsum+=depth;taps.push([if end=="M" {0} else {L},m,depth,end]);}
  if depthsum>L {fail("tap depths exceed L");}
 }
 if fam=="steps" || fam=="double" {
  let F=o.F;let P=o.P;let T=o.T;let Q=o.Q;
  for v in [[F,P],[T,Q]] {if v[1]<r.Pmin || v[1]>=D || v[1]!=v[1].floor() {fail("step diameter outside catalogue selection");}if v[0]<pn("step_min") || v[0]>pn("step_ratio")*v[1] {fail("step length outside catalogue limits");}}
  if fam=="steps" {seg=[[-F,F,P],[0,L,D],[L,T,Q]];} else {
   let H=o.H;let G=o.G;let Z=o.Z;let V=o.V;
   if !(F>pn("step_min") && T>pn("step_min") && H>=pn("double_Hmin") && H<F && Z>=pn("double_Hmin") && Z<T) {fail("double-step lengths invalid");}
   if !(P<G && G<D && Q<V && V<D && G>=r.Gmin && G<=r.Gmax && V>=r.Gmin && V<=r.Gmax && P<=r.Pmax && Q<=r.Pmax) {fail("double-step diameters invalid");}
   seg=[[-F,F-H,P],[-H,H,G],[0,L,D],[L,Z,V],[L+Z,T-Z,Q]];
  }
  if F+L+T>r.Ymax {fail("overall Y exceeds catalogue maximum");}
 }
 if fam=="rings" || fam=="keys" {
  if "P" in required {let p=o.P;if p<r.Pspan || p>L-r.Pend {fail("P outside catalogue groove span");}let x=(L-p)/2;grooves=groove(grooves,x,D,"Left base");grooves=groove(grooves,L-x-d.groove_m,D,"Right base");}
  else {let a=if fam=="rings" {o.B} else {o.F};let b=o.S;if !(a>=r.end_min && a<L/2 && b>=r.end_min && b<L/2) {fail("groove end distances outside catalogue range");}grooves=groove(grooves,a-d.groove_m,D,"Left base");grooves=groove(grooves,L-b,D,"Right base");}
 }
 for k in ["TA","TB","TL","TR","TF","TT"] {if !(k in o) {continue;}let v=o[k];if v<pn("groove_end_min") || v>pn("groove_position_max") {fail("groove position outside catalogue limits");}
  let diam=if k=="TF" {o.P} else if k=="TT" {o.Q} else {D};let gd=dim(diam);let x=if k in ["TA","TL"] {v-gd.groove_m} else if k in ["TB","TR"] {L-v} else if k=="TF" {-o.F+v-gd.groove_m} else {L+o.T-v};
  if (k=="TF" && v>o.F) || (k=="TT" && v>o.T) || (!(k in ["TF","TT"]) && v>L) {fail("groove position outside section");}grooves=groove(grooves,x,diam,k);
 }
 if fam=="keys" {let prev=o.F;for keys in [["KA","A"],["KB","B"],["KC","C"]] {let a=keys[0];let b=keys[1];if !(a in o) {continue;}if o[a]<prev || o[a]+o[b]>L-o.S {fail("keyways must be ordered between grooves");}slots=keyway(slots,o[a],o[b],D,a);prev=o[a]+o[b];}}
 else {
  if "KZ" in o && !("KC" in o && "WKC" in o) {fail("KZ requires KC and WKC");}
  if "KC" in o {slots=keyway(slots,o.KC,o.A,D,"KC");}
  if "WKC" in o {slots=keyway(slots,o.WKC,o.C,D,"WKC");slots=keyway(slots,o.WKC+o.C+o.K,o.E,D,"K");}
  if "KZ" in o {slots=keyway(slots,o.KZ,o.Z,D,"KZ");}
 }
 for k in ["PKC","QKC"] {if !(k in o) {continue;}let diam=if k=="PKC" {o.P} else {o.Q};let n=if k=="PKC" {o.F} else {o.T};let x=if k=="PKC" {-o.F} else {L+o.T-o[k]};if diam<=pn("end_key_min_d") || o[k]>min(n,pn(if fam=="double" {"end_key_max_double"} else {"end_key_max"})) {fail("shaft-end keyway outside catalogue limits");}slots=keyway(slots,x,o[k],diam,k);}
 let flat=false;for k in ["FC","WFC","SFC","KFC"] {if k in o {flat=true;}}
 if flat && D<pn("flat_min_d") {fail("set screw flats unavailable on this diameter");}
 let h=d.flat_h;if fam=="double" {h=pn(if D<=pn("double_flat_break") {"double_flat_small"} else {"double_flat_large"});}
 let flatmax=pn(if fam=="double" {"double_flat_max"} else {"flat_length_max"});
 if "FC" in o {if o.G>flatmax {fail("flat exceeds catalogue maximum");}slots=main_slot(slots,o.FC,o.G,D,h,D,"FC",0,L);}
 if "WFC" in o {if max(o.J,o.V)>flatmax {fail("flat exceeds catalogue maximum");}slots=main_slot(slots,o.WFC,o.J,D,h,D,"WFC",0,L);slots=main_slot(slots,o.WFC+o.J+o.W,o.V,D,h,D,"WFC second",90,L);}
 if "SFC" in o || "KFC" in o {let k=if "SFC" in o {"SFC"} else {"KFC"};let n=if k=="SFC" {o.SG} else {o.KG};if n>pn("angle_flat_max") || o.AG<=0 || o.AG>=360 {fail("angled flat outside catalogue limits");}if k=="SFC" {slots=main_slot(slots,o[k],n,D,h,D,"SFC reference",0,L);}slots=main_slot(slots,o[k],n,D,h,D,k+" angled",o.AG,L);}
 if "SC" in o {let w=d.wrench_w;if typ.ends_with("TS") && r.tolerance=="g7" && table("tap_wrench",g(D))!=() {w=table("tap_wrench",g(D),"W");}let n=d.wrench_l;if w==0 {fail("wrench flats unavailable on this diameter");}let x=o.SC;if x!=0 && x<pn("position_min") {fail("SC must be zero or at least one");}
  let m=0;if "M" in o {m=o.M;}else if "MD" in o {m=o.MD;}
  if fam in ["tap","taps"] && x<=m*pn("deep_factor") && w-m<pn("clearance") {fail("wrench flat leaves insufficient wall at tap");}
  slots=main_slot(slots,x,n,D,(D-w)/2,D,"SC upper",0,L);slots=main_slot(slots,x,n,D,(D-w)/2,D,"SC lower",180,L);
 }
 if "KWC" in o {let n=o.KWC;let w=d.kwc_w;if w==0 || L>pn("kwc_length_max") || n>min(o.B,o.S)-d.groove_m {fail("KWC outside catalogue limits");}for x in [0,L-n] {for angle in [0,180] {slots=main_slot(slots,x,n,D,(D-w)/2,D,"KWC",angle,L);}}}
 if "UC" in o {if d.uc_d==0 {fail("UC unavailable on this diameter");}if o.UC<pn("position_min") || o.UC+d.uc_l>L {fail("UC outside catalogue length");}grooves.push([o.UC,d.uc_l,d.uc_d,D,"UC"]);}
 if "CD" in o {let c=o.CD;let selection=table("chamfers",g(c));if selection==() {fail("CD outside catalogue selection");}if D<selection.Dmin || D>selection.Dmax {fail("CD outside catalogue selection");}chamfers.push([0,c,D,"Left CD"]);if fam=="keys" {chamfers.push([L,-c,D,"Right CD"]);}}
 for k in ["PM","QM"] {if !(k in o) {continue;}let m=o[k];let diam=if k=="PM" {o.P} else {o.Q};let choices=[];for a in table("limits","end_taps","value").split("|") {choices.push(parse_float(a));}
  if !(m in choices) || diam-m<pn("tap_wall_d") || diam<pn("tap_dmin") || diam>pn("tap_dmax") {fail("end tap outside catalogue selection");}if m==2.6 {fail("M2.6 pitch is not published; unsupported thread");}
  let depth=m*pn("tap_factor");if depth>o[if k=="PM" {"F"} else {"T"}] {fail("end tap exceeds step length");}taps.push([if k=="PM" {seg[0][0]} else {L+o.T},m,depth,k]);
 }
 if "LKC" in o && L>=pn("lkc_max") {fail("LKC not applicable at this length");}
 let spans=[];
 for s in slots {if s[4]==D && !(s[5] in ["SC lower","SFC angled","KWC"]) {spans.push([s[0],s[0]+s[1],s[5]]);}}
 for a in grooves {spans.push([a[0],a[0]+a[1],a[4]]);}
 // Stable insertion sort by start, end, then label, matching Python's tuple sort.
 for i in 1..spans.len() {let j=i;while j>0 {let a=spans[j-1];let b=spans[j];if a[0]<b[0] || (a[0]==b[0] && (a[1]<b[1] || (a[1]==b[1] && a[2]<=b[2]))) {break;}spans[j-1]=b;spans[j]=a;j-=1;}}
 for i in 1..spans.len() {let a=spans[i-1];let b=spans[i];if a[2].starts_with("SC") && b[2].starts_with("SC") {continue;}if b[0]-a[1]<pn("clearance") && !(fam=="keys" && (a[2].ends_with("base") || b[2].ends_with("base"))) {fail("machining needs at least 2 mm clearance");}}
 let shape=#{code:code,D:D,L:L,row:r,segments:seg,grooves:grooves,slots:slots,taps:taps,chamfers:chamfers,options:o};
 let parameters=geometry_parameters(shape);
 #{configuration:"base",parameters:parameters,properties:#{part_number:code,material:r.material,surface:r.surface,description:description(shape),shape:shape}}
}
fn geometry_parameters(s) {
 let p=#{raw:"'"+s.code+"'"};
 for tag in ["segments","grooves","slots","taps","chamfers"] {
  let cols=table("model",tag,"columns").split("|");let count=table("model",tag,"count").to_int();let items=s[tag];
  for i in 0..count {let pre=tag+g(i)+"_";p[pre+"on"]=if i<items.len() {"1"} else {"0"};
   if i<items.len() {let a=items[i];for j in 0..cols.len() {p[pre+cols[j]]=g(a[j])+" mm";}}
  }
 }
 // Slot angle is converted to unitless direction coefficients, not an angle expression.
 for i in 0..s.slots.len() {let a=s.slots[i][6]*pn("radians_per_degree");p["slots"+g(i)+"_co"]=cos(a).to_string();p["slots"+g(i)+"_si"]=sin(a).to_string();}
 p
}
fn fields(configuration,p) {#{raw:p.raw.sub_string(1,p.raw.len()-2)}}
fn no_match(raw) {fail("expected E-<type><D>-<L>[-options]")}
fn fmt3(x) {
 let v=(x.to_float().abs()*1000.0).round().to_int().to_string();while v.len()<4 {v="0"+v;}
 (if x<0 {"-"} else {"+"})+v.sub_string(0,v.len()-3)+"."+v.sub_string(v.len()-3,3)
}
fn description(s) {
 let r=s.row;
 let tolerance="";if "LKC" in s.options {let v=pn(if s.L<pn("lkc_break") {"lkc_short"} else {"lkc_long"});tolerance="; LKC length tolerance +/-"+g(v)+" mm";}
 "MISUMI rotary shaft "+s.code+"; "+r.material+"; "+r.surface+"; D "+r.tolerance+" "+fmt3(r.tol_upper)+"/"+fmt3(r.tol_lower)+" mm"+tolerance+"; unspecified edges (appearance, approximate) omitted"
}
