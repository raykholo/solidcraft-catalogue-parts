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
// SolidCraft caps a generator function's expression depth at 16, so resolve() hands each option
// group to its own shallow helper. The checks and their order match the Python parser.
fn floats(text) {let out=[];for a in text.split("|") {out.push(parse_float(a));}out}
fn add_option(o,s) {let t=token(s);let k=t[0];if k=="G" && "KFC" in o {k="KG";}if k in o {fail("duplicate option "+k);}o[k]=t[1];o}
fn split_required(r) {let required=[];for k in r.required.to_string().split("|") {if k!="" {required.push(k);}}required}
fn add_parents(parents,a) {for i in 1..a.len() {let child=a[i];parents[child]=a[0];}parents}
fn option_rules(fam,required) {
 let groups=table("rules",fam,"groups").split(" ");let allowed=required;let parents=#{};
 for group in groups {let a=group.split(":");allowed+=a;parents=add_parents(parents,a);}
 #{groups:groups,allowed:allowed,parents:parents}
}
fn tap_required(required) {let rr=[];for k in required {let kk=k;if k=="M" {kk="MD";}rr.push(kk);}rr}
// Every unsupported option is named, sorted, as the Python generator does.
fn add_unknown(bad,allowed,k) {if !(k in allowed) {bad.push(k);}bad}
fn join_one(t,x) {if t=="" {x} else {t+", "+x}}
fn check_unknown(o,allowed) {
 let bad=[];for k in o.keys() {bad=add_unknown(bad,allowed,k);}
 if bad.len()==0 {return;}
 bad.sort();let t="";for x in bad {t=join_one(t,x);}
 fail("unsupported options: "+t);
}
fn check_option(o,allowed,k) {
 if !(k in allowed) {fail("unsupported options: "+k);}
 let v=o[k];
 if k=="LKC" {if v!=() {fail("LKC takes no value");}return;}
 if v==() {fail(k+" requires a value");}
}
fn required_step(k,fam) {
 let fractional=k in ["M","N","MD"];
 if k in ["F","T","H","Z"] && fam in ["steps","double"] {fractional=true;}
 if k in ["F","T","H","Z","B","S","KA","A","P"] && !(fam in ["tap","taps","steps","double"]) {fractional=true;}
 if fractional {return pn("fractional_step");}
 pn("integer_step")
}
fn alteration_step(fam,head,k) {let st=table("alterations",fam+":"+head,"step");if k=="AG" {return pn("angle_step");}st}
fn check_group_key(o,fam,head,k) {
 if !(k in o) {fail(head+" requires "+k);}
 if k=="LKC" {return;}
 let step=alteration_step(fam,head,k);
 inc(o[k],step);
}
fn check_group(o,fam,group) {
 let a=group.split(":");if !(a[0] in o) {return;}
 for k in a {check_group_key(o,fam,a[0],k);}
}
fn check_orphan(o,required,groups,k) {
 if !(k in o) || k in required {return;}
 let found=false;for group in groups {let a=group.split(":");if a[0] in o && k in a {found=true;}}
 if !found {fail("orphan option "+k);}
}
fn main_tap(s,end) {
 let o=s.o;let L=s.L;
 let k=end;if end=="M" && "MD" in o {k="MD";}
 let m=o[k];let choices=floats(s.r.tap_choices.to_string());
 if !(m in choices) {fail("thread not in catalogue selection");}
 if m==2.6 {fail("M2.6 pitch is not published; unsupported thread");}
 let deep=k=="MD";
 if deep && (m in [2,2.6,24,30] || m*pn("deep_clearance_factor")+pn("deep_clearance_add")>L) {fail("MD not applicable to size or length");}
 let factor="tap_factor";if deep {factor="deep_factor";}
 let x=L;if end=="M" {x=0;}
 [x,m,m*pn(factor),end]
}
fn main_taps(s) {
 if s.fam!="tap" && s.fam!="taps" {return s;}
 let ends=["M"];if s.fam=="taps" {ends.push("N");}
 let depthsum=0.0;let taps=s.taps;
 for end in ends {let t=main_tap(s,end);depthsum+=t[2];taps.push(t);}
 if depthsum>s.L {fail("tap depths exceed L");}
 s.taps=taps;s
}
fn check_step(r,D,n,p) {
 if p<r.Pmin || p>=D || p!=p.floor() {fail("step diameter outside catalogue selection");}
 if n<pn("step_min") || n>pn("step_ratio")*p {fail("step length outside catalogue limits");}
}
fn double_segments(o,r,D,L) {
 let F=o.F;let P=o.P;let T=o.T;let Q=o.Q;let H=o.H;let G=o.G;let Z=o.Z;let V=o.V;
 let lengths=F>pn("step_min") && T>pn("step_min");
 if lengths {lengths=H>=pn("double_Hmin") && H<F;}
 if lengths {lengths=Z>=pn("double_Hmin") && Z<T;}
 if !lengths {fail("double-step lengths invalid");}
 let diameters=P<G && G<D && Q<V && V<D;
 if diameters {diameters=G>=r.Gmin && G<=r.Gmax && V>=r.Gmin && V<=r.Gmax;}
 if diameters {diameters=P<=r.Pmax && Q<=r.Pmax;}
 if !diameters {fail("double-step diameters invalid");}
 [[-F,F-H,P],[-H,H,G],[0,L,D],[L,Z,V],[L+Z,T-Z,Q]]
}
fn steps(s) {
 if s.fam!="steps" && s.fam!="double" {return s;}
 let o=s.o;let D=s.D;let L=s.L;let F=o.F;let P=o.P;let T=o.T;let Q=o.Q;
 check_step(s.r,D,F,P);check_step(s.r,D,T,Q);
 if s.fam=="steps" {s.seg=[[-F,F,P],[0,L,D],[L,T,Q]];} else {s.seg=double_segments(o,s.r,D,L);}
 if F+L+T>s.r.Ymax {fail("overall Y exceeds catalogue maximum");}
 s
}
fn base_grooves(s) {
 if s.fam!="rings" && s.fam!="keys" {return s;}
 let o=s.o;let r=s.r;let D=s.D;let L=s.L;let gm=s.d.groove_m;let gr=s.grooves;
 if "P" in s.required {
  let p=o.P;if p<r.Pspan || p>L-r.Pend {fail("P outside catalogue groove span");}
  let x=(L-p)/2;gr=groove(gr,x,D,"Left base");gr=groove(gr,L-x-gm,D,"Right base");
 } else {
  let a=();if s.fam=="rings" {a=o.B;} else {a=o.F;}
  let b=o.S;
  let inside=a>=r.end_min && a<L/2;
  if inside {inside=b>=r.end_min && b<L/2;}
  if !inside {fail("groove end distances outside catalogue range");}
  gr=groove(gr,a-gm,D,"Left base");gr=groove(gr,L-b,D,"Right base");
 }
 s.grooves=gr;s
}
fn position_groove(s,k) {
 let o=s.o;let L=s.L;let v=o[k];
 if v<pn("groove_end_min") || v>pn("groove_position_max") {fail("groove position outside catalogue limits");}
 let diam=s.D;if k=="TF" {diam=o.P;} else if k=="TT" {diam=o.Q;}
 let gd=dim(diam);let x=0;
 if k in ["TA","TL"] {x=v-gd.groove_m;} else if k in ["TB","TR"] {x=L-v;} else if k=="TF" {x=-o.F+v-gd.groove_m;} else {x=L+o.T-v;}
 let outside=false;
 if k=="TF" {outside=v>o.F;} else if k=="TT" {outside=v>o.T;} else {outside=v>L;}
 if outside {fail("groove position outside section");}
 groove(s.grooves,x,diam,k)
}
fn position_grooves(s) {for k in ["TA","TB","TL","TR","TF","TT"] {if k in s.o {s.grooves=position_groove(s,k);}}s}
fn check_key_order(o,L,prev,a,b) {if o[a]<prev || o[a]+o[b]>L-o.S {fail("keyways must be ordered between grooves");}}
fn ordered_keys(s) {
 let o=s.o;let sl=s.slots;let prev=o.F;
 for keys in [["KA","A"],["KB","B"],["KC","C"]] {
  let a=keys[0];let b=keys[1];if !(a in o) {continue;}
  check_key_order(o,s.L,prev,a,b);sl=keyway(sl,o[a],o[b],s.D,a);prev=o[a]+o[b];
 }
 sl
}
fn option_keys(s) {
 let o=s.o;let D=s.D;let sl=s.slots;
 if "KZ" in o && !("KC" in o && "WKC" in o) {fail("KZ requires KC and WKC");}
 if "KC" in o {sl=keyway(sl,o.KC,o.A,D,"KC");}
 if "WKC" in o {sl=keyway(sl,o.WKC,o.C,D,"WKC");sl=keyway(sl,o.WKC+o.C+o.K,o.E,D,"K");}
 if "KZ" in o {sl=keyway(sl,o.KZ,o.Z,D,"KZ");}
 sl
}
fn keyways(s) {if s.fam=="keys" {s.slots=ordered_keys(s);} else {s.slots=option_keys(s);}s}
fn end_key(s,k) {
 let o=s.o;let diam=();let n=();let x=();
 if k=="PKC" {diam=o.P;n=o.F;x=-o.F;} else {diam=o.Q;n=o.T;x=s.L+o.T-o[k];}
 let limit="end_key_max";if s.fam=="double" {limit="end_key_max_double";}
 if diam<=pn("end_key_min_d") || o[k]>min(n,pn(limit)) {fail("shaft-end keyway outside catalogue limits");}
 keyway(s.slots,x,o[k],diam,k)
}
fn end_keys(s) {for k in ["PKC","QKC"] {if k in s.o {s.slots=end_key(s,k);}}s}
fn angled_flat(sl,o,D,h,L) {
 let k="KFC";let n=o.KG;if "SFC" in o {k="SFC";n=o.SG;}
 if n>pn("angle_flat_max") || o.AG<=0 || o.AG>=360 {fail("angled flat outside catalogue limits");}
 if k=="SFC" {sl=main_slot(sl,o[k],n,D,h,D,"SFC reference",0,L);}
 main_slot(sl,o[k],n,D,h,D,k+" angled",o.AG,L)
}
fn flats(s) {
 let o=s.o;let D=s.D;let L=s.L;
 let flat=false;for k in ["FC","WFC","SFC","KFC"] {if k in o {flat=true;}}
 if flat && D<pn("flat_min_d") {fail("set screw flats unavailable on this diameter");}
 let h=s.d.flat_h;
 if s.fam=="double" {let key="double_flat_large";if D<=pn("double_flat_break") {key="double_flat_small";}h=pn(key);}
 let maxkey="flat_length_max";if s.fam=="double" {maxkey="double_flat_max";}
 let flatmax=pn(maxkey);let sl=s.slots;
 if "FC" in o {if o.G>flatmax {fail("flat exceeds catalogue maximum");}sl=main_slot(sl,o.FC,o.G,D,h,D,"FC",0,L);}
 if "WFC" in o {
  if max(o.J,o.V)>flatmax {fail("flat exceeds catalogue maximum");}
  sl=main_slot(sl,o.WFC,o.J,D,h,D,"WFC",0,L);sl=main_slot(sl,o.WFC+o.J+o.W,o.V,D,h,D,"WFC second",90,L);
 }
 if "SFC" in o || "KFC" in o {sl=angled_flat(sl,o,D,h,L);}
 s.slots=sl;s
}
fn wrench(s) {
 let o=s.o;if !("SC" in o) {return s;}
 let D=s.D;let L=s.L;let w=s.d.wrench_w;
 if s.typ.ends_with("TS") && s.r.tolerance=="g7" && table("tap_wrench",g(D))!=() {w=table("tap_wrench",g(D),"W");}
 let n=s.d.wrench_l;if w==0 {fail("wrench flats unavailable on this diameter");}
 let x=o.SC;if x!=0 && x<pn("position_min") {fail("SC must be zero or at least one");}
 let m=0;if "M" in o {m=o.M;} else if "MD" in o {m=o.MD;}
 if s.fam in ["tap","taps"] && x<=m*pn("deep_factor") && w-m<pn("clearance") {fail("wrench flat leaves insufficient wall at tap");}
 let sl=main_slot(s.slots,x,n,D,(D-w)/2,D,"SC upper",0,L);
 s.slots=main_slot(sl,x,n,D,(D-w)/2,D,"SC lower",180,L);s
}
fn kwc_pair(sl,x,n,D,t,L) {sl=main_slot(sl,x,n,D,t,D,"KWC",0,L);main_slot(sl,x,n,D,t,D,"KWC",180,L)}
fn kwc(s) {
 let o=s.o;if !("KWC" in o) {return s;}
 let D=s.D;let L=s.L;let n=o.KWC;let w=s.d.kwc_w;
 let room=min(o.B,o.S)-s.d.groove_m;
 if w==0 || L>pn("kwc_length_max") || n>room {fail("KWC outside catalogue limits");}
 let t=(D-w)/2;let sl=s.slots;
 for x in [0,L-n] {sl=kwc_pair(sl,x,n,D,t,L);}
 s.slots=sl;s
}
fn undercut(s) {
 let o=s.o;if !("UC" in o) {return s;}
 let d=s.d;if d.uc_d==0 {fail("UC unavailable on this diameter");}
 if o.UC<pn("position_min") || o.UC+d.uc_l>s.L {fail("UC outside catalogue length");}
 let gr=s.grooves;gr.push([o.UC,d.uc_l,d.uc_d,s.D,"UC"]);s.grooves=gr;s
}
fn chamfer(s) {
 let o=s.o;if !("CD" in o) {return s;}
 let D=s.D;let c=o.CD;let selection=table("chamfers",g(c));
 if selection==() {fail("CD outside catalogue selection");}
 if D<selection.Dmin || D>selection.Dmax {fail("CD outside catalogue selection");}
 let ch=s.chamfers;ch.push([0,c,D,"Left CD"]);if s.fam=="keys" {ch.push([s.L,-c,D,"Right CD"]);}
 s.chamfers=ch;s
}
fn end_tap(s,k) {
 let o=s.o;let m=o[k];let diam=();let span=();let x=();
 if k=="PM" {diam=o.P;span=o.F;x=s.seg[0][0];} else {diam=o.Q;span=o.T;x=s.L+o.T;}
 let choices=floats(table("limits","end_taps","value"));
 if !(m in choices) || diam-m<pn("tap_wall_d") || diam<pn("tap_dmin") || diam>pn("tap_dmax") {fail("end tap outside catalogue selection");}
 if m==2.6 {fail("M2.6 pitch is not published; unsupported thread");}
 let depth=m*pn("tap_factor");if depth>span {fail("end tap exceeds step length");}
 let taps=s.taps;taps.push([x,m,depth,k]);taps
}
fn end_taps(s) {for k in ["PM","QM"] {if k in s.o {s.taps=end_tap(s,k);}}s}
// Stable insertion sort by start, end, then label, matching Python's tuple sort.
fn span_before(a,b) {if a[0]!=b[0] {return a[0]<b[0];}if a[1]!=b[1] {return a[1]<b[1];}a[2]<=b[2]}
fn swap_back(spans,j) {let a=spans[j-1];spans[j-1]=spans[j];spans[j]=a;spans}
fn in_order(spans,j) {let a=spans[j-1];let b=spans[j];span_before(a,b)}
fn sink(spans,i) {
 let j=i;
 while j>0 {if in_order(spans,j) {break;}spans=swap_back(spans,j);j-=1;}
 spans
}
fn sort_spans(spans) {for i in 1..spans.len() {spans=sink(spans,i);}spans}
fn check_gap(fam,a,b) {
 if a[2].starts_with("SC") && b[2].starts_with("SC") {return;}
 if b[0]-a[1]>=pn("clearance") {return;}
 if fam=="keys" && (a[2].ends_with("base") || b[2].ends_with("base")) {return;}
 fail("machining needs at least 2 mm clearance");
}
fn span_of(a,label) {let start=a[0];let end=start+a[1];[start,end,label]}
fn spaced_slot(D,a) {
 if a[4]!=D {return false;}
 let label=a[5];
 !(label in ["SC lower","SFC angled","KWC"])
}
fn add_slot_span(spans,D,a) {
 if !spaced_slot(D,a) {return spans;}
 let span=span_of(a,a[5]);spans.push(span);spans
}
fn add_groove_span(spans,a) {let span=span_of(a,a[4]);spans.push(span);spans}
fn check_pair(fam,spans,i) {let a=spans[i-1];let b=spans[i];check_gap(fam,a,b);}
fn check_spacing(s) {
 let spans=[];
 for a in s.slots {spans=add_slot_span(spans,s.D,a);}
 for a in s.grooves {spans=add_groove_span(spans,a);}
 spans=sort_spans(spans);
 for i in 1..spans.len() {check_pair(s.fam,spans,i);}
}
fn resolve(fields) {
 let code=fields.raw; code.trim(); code=code.to_upper();let tokens=code.split("-");
 if tokens.len()<3 || tokens[0]!="E" {return fail("expected E-<type><D>-<L>[-options]");}
 let head=token(tokens[1]);let typ="E-"+head[0];let D=head[1];let L=parse_float(tokens[2]);
 let rk=typ+":"+g(D);
 if table("families",rk)==() {fail("type and diameter not in catalogue table");}
 // Missing lookup keys use the host's typed table refusal.
 let r=row("families",rk,"type|D|family|tolerance|tol_upper|tol_lower|Lmin|Lmax|step|required|material|surface|tap_choices|Ymax|Pmin|Gmin|Gmax|Pmax|end_min|Pspan|Pend|accessories|source|page|status");
 let d=dim(D);let fam=r.family;let o=#{};
 for i in 3..tokens.len() {o=add_option(o,tokens[i]);}
 let required=split_required(r);
 let rules=option_rules(fam,required);
 if fam=="tap" && "MD" in o {required=tap_required(required);}
 if "M" in o && "MD" in o {fail("M and MD are mutually exclusive");}
 check_unknown(o,rules.allowed);
 for k in o.keys() {check_option(o,rules.allowed,k);}
 for k in required {if !(k in o) {fail("missing required options: "+k);}}
 if L<r.Lmin || L>r.Lmax {fail("L outside catalogue row range");}inc(L,r.step);
 for k in required {inc(o[k],required_step(k,fam));}
 for group in rules.groups {check_group(o,fam,group);}
 for k in rules.parents.keys() {check_orphan(o,required,rules.groups,k);}
 let s=#{code:code,typ:typ,D:D,L:L,r:r,d:d,fam:fam,o:o,required:required,seg:[[0,L,D]],grooves:[],slots:[],taps:[],chamfers:[]};
 s=main_taps(s);s=steps(s);s=base_grooves(s);s=position_grooves(s);s=keyways(s);s=end_keys(s);
 s=flats(s);s=wrench(s);s=kwc(s);s=undercut(s);s=chamfer(s);s=end_taps(s);
 if "LKC" in o && L>=pn("lkc_max") {fail("LKC not applicable at this length");}
 check_spacing(s);
 let shape=#{code:code,D:D,L:L,row:r,segments:s.seg,grooves:s.grooves,slots:s.slots,taps:s.taps,chamfers:s.chamfers,options:o};
 let parameters=geometry_parameters(shape);
 #{configuration:"base",parameters:parameters,properties:#{part_number:code,material:r.material,surface:r.surface,description:description(shape),shape:shape}}
}
fn put_cell(p,key,v) {let text=g(v)+" mm";p[key]=text;p}
fn put_item(p,pre,cols,a) {for j in 0..cols.len() {let key=pre+cols[j];p=put_cell(p,key,a[j]);}p}
fn put_slot(p,pre,cols,items,i) {
 let key=pre+"on";
 if i>=items.len() {p[key]="0";return p;}
 p[key]="1";
 put_item(p,pre,cols,items[i])
}
fn put_tag(p,s,tag) {
 let cols=table("model",tag,"columns").split("|");let count=table("model",tag,"count").to_int();let items=s[tag];
 for i in 0..count {let pre=tag+g(i)+"_";p=put_slot(p,pre,cols,items,i);}
 p
}
// Slot angle is converted to unitless direction coefficients, not an angle expression.
// SolidCraft's script engine has no trigonometry, and catalogue angles are whole 15 degree steps (limits
// angle_step), so the coefficients are Python's math.cos/math.sin of each step, checked by the model contract test.
fn turn15() { [["1.0","0.0"],["0.9659258262890683","0.25881904510252074"],["0.8660254037844387","0.49999999999999994"],["0.7071067811865476","0.7071067811865475"],["0.5000000000000001","0.8660254037844386"],["0.25881904510252074","0.9659258262890683"],["6.123233995736766e-17","1.0"],["-0.25881904510252085","0.9659258262890683"],["-0.4999999999999998","0.8660254037844387"],["-0.7071067811865475","0.7071067811865476"],["-0.8660254037844387","0.49999999999999994"],["-0.9659258262890682","0.258819045102521"],["-1.0","1.2246467991473532e-16"],["-0.9659258262890683","-0.2588190451025208"],["-0.8660254037844386","-0.5000000000000001"],["-0.7071067811865477","-0.7071067811865475"],["-0.5000000000000004","-0.8660254037844384"],["-0.25881904510252063","-0.9659258262890683"],["-1.8369701987210297e-16","-1.0"],["0.2588190451025203","-0.9659258262890684"],["0.5000000000000001","-0.8660254037844386"],["0.7071067811865474","-0.7071067811865477"],["0.8660254037844384","-0.5000000000000004"],["0.9659258262890683","-0.2588190451025207"]] }
fn put_angle(p,i,degrees) {
 let step=degrees.to_float()/15.0;let pre="slots"+g(i);
 if step!=step.floor() || step<0.0 || step>=24.0 {throw "slot angle "+g(degrees)+" is not a whole 15 degree step";}
 let cs=turn15()[step.to_int()];
 p[pre+"_co"]=cs[0];p[pre+"_si"]=cs[1];p
}
fn geometry_parameters(s) {
 let p=#{raw:"'"+s.code+"'"};
 for tag in ["segments","grooves","slots","taps","chamfers"] {p=put_tag(p,s,tag);}
 for i in 0..s.slots.len() {let slot=s.slots[i];p=put_angle(p,i,slot[6]);}
 let lo=near_end(s.segments);
 for i in 0..s.taps.len() {p=put_dir(p,i,s.taps[i],lo);}
 p
}
// Taps sit at an end of the shaft: 1 drills +X from the near end, -1 drills -X from the far end.
fn lower(lo,v) {if v<lo {v} else {lo}}
fn near_end(segments) {let lo=segments[0][0];for seg in segments {lo=lower(lo,seg[0]);}lo}
fn put_dir(p,i,tap,lo) {let key="taps"+g(i)+"_dir";p[key]=if tap[0]<=lo {"1"} else {"-1"};p}
fn fields(configuration,p) {#{raw:p.raw.sub_string(1,p.raw.len()-2)}}
fn no_match(raw) {fail("expected E-<type><D>-<L>[-options]")}
fn fmt3(x) {
 let v=(x.to_float().abs()*1000.0).round().to_int().to_string();while v.len()<4 {v="0"+v;}
 let sign="+";if x<0 {sign="-";}
 sign+v.sub_string(0,v.len()-3)+"."+v.sub_string(v.len()-3,3)
}
fn lkc_tolerance(L) {
 let key="lkc_long";if L<pn("lkc_break") {key="lkc_short";}
 let v=g(pn(key));
 "; LKC length tolerance +/-"+v+" mm"
}
fn description(s) {
 let r=s.row;
 let tolerance="";
 if "LKC" in s.options {tolerance=lkc_tolerance(s.L);}
 let text="MISUMI rotary shaft "+s.code+"; "+r.material+"; "+r.surface;
 text+="; D "+r.tolerance+" "+fmt3(r.tol_upper)+"/"+fmt3(r.tol_lower)+" mm";
 text+=tolerance+"; unspecified edges (appearance, approximate) omitted";
 text
}
