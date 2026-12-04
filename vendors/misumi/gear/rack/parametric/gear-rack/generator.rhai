// Independent ordering resolver. All dimensional values come from catalogue tables.
fn fail(s) { refuse("invalid",s) }
fn g(x) { let f=x.to_float(); if f==f.floor() {f.to_int().to_string()} else {f.to_string()} }
fn digits(s) { if s=="" {return false;} for ch in s.chars() {if !"0123456789".contains(ch) {return false;}} true }
fn integer(s,message) {if !digits(s) {fail(message);} parse_int(s)}
// Hole positions per hole mode, one flat branch each: inside resolve() the else-if chain nested past the in-function
// expression depth limit (16).
fn hole_positions(t, machining, a, length, lr, lim, md, fixed) {
 let holes=[];
 if t.mode=="fixed" {
   if a.len()>0 {fail("Fixed hole positions do not accept position options");}
   if machining=="N" {return holes;}
   if lr.K==0 {fail("Nominal 100 is available only without holes");}
   // One operation per step: the nested arithmetic exceeded the in-function expression depth limit.
   let gaps=lr.K-1; let span=lr.B*gaps; let rest=length-span; let first=rest/2.0;
   for i in 0..lr.K {let step=i*lr.B; holes.push(first+step);}
  return holes;
 }
 if t.mode=="quantity" {
   if machining=="N" {fail("Hole quantity type requires HT, ST or Z");}
   let e="Specify K hole count followed by B pitch";
   if a.len()!=2 || !a[0].starts_with("K") || !a[1].starts_with("B") {fail(e);}
   let k=integer(a[0].sub_string(1),e);let b=integer(a[1].sub_string(1),e);
   if k<lim.K_min || k>lim.K_max || b<lim.B_min || b>lim.B_max {fail("Hole count or pitch outside catalogue range (K 2..12, B 50..500)");}
   let f=(length-b*(k-1))/2.0;if f<lim.end_min {fail("End distance F must be at least 15 mm");}
   for i in 0..k {holes.push(f+i*b);}
  return holes;
 }
 if machining=="N" {
   if t.mode=="position" || a.len()>0 {fail("This hole configuration requires machining and positions");}
  return holes;
 }
  let maximum=if fixed {lim.position_count_fixed} else {lim.position_count_free};
  if a.len()<1 || a.len()>maximum {fail("Specify one to three fixed-length or one to four free-length positions");}
  let lo=if fixed {lr.position_min} else if md<=1.5 {lim.position_min_small} else {lim.position_min_large};
  let hi=if fixed {lr.position_max} else if md<=1.5 {lim.position_max_small} else {lim.position_max_large};
  let sum=0;for i in 0..a.len() {
   let e="Positions must be ordered A, B, C, D in integer millimetres";
   if !a[i].starts_with("ABCD".sub_string(i,1)) {fail(e);} let n=integer(a[i].sub_string(1),e);
   if n<lo || n>hi {fail("Hole position increment outside catalogue range");} sum+=n;holes.push(sum);
  }
  if sum>length-lim.remainder {fail("Sum of hole position increments must not exceed L minus 5 mm");}
 holes
}

fn resolve(fields) {
 let code = fields.raw; code.trim(); code = code.to_upper();let a=code.split("-");
 let shape="Expected a catalogue square-section rack type, module and hole specification";
 if a.len()<3 || a[0]!="E" {fail(shape);}
 let head=a[1];let cut=0;for i in 0..head.len() {if "0123456789".contains(head.sub_string(i,1)) {cut=i;break;}}
 if cut==0 {fail(shape);} let typ="E-"+head.sub_string(0,cut);let mt=head.sub_string(cut);
 let t=table("types",typ);if t==() {fail(shape);}
 if !mt.contains(".") {fail(shape);} let md=parse_float(mt);
 let s=table("section",g(md)+"/"+g(t.stainless));if s==() {fail("Module is not listed for this type");}
 let lim=table("limits","limits");let end=0;let ec=0;
 let last=a[a.len()-1];
 if last.starts_with("MC") || last.starts_with("WMC") {
  let v=a.pop();let prefix=if v.starts_with("WMC") {3} else {2};let number=v.sub_string(prefix);
  if !digits(number) {fail("Length or nominal model is not listed");}
  end=parse_int(number);ec=if prefix==3 {2} else {1};
  let allowed=table("end_taps",g(md),"allowed").to_string().split("|");
  if !(g(end) in allowed) {fail("End thread selection is not listed for this module");}
 }
 a.remove(0);a.remove(0);let fixed=t.mode=="fixed" || t.mode=="position";let lr=();let length=0.0;
 let length_error="Length or nominal model is not listed";
 if a.len()<2 {fail(length_error);}
 if fixed {let nominal=integer(a.remove(0),length_error);lr=table("length",g(md)+"/"+g(nominal));if lr==() {fail(length_error);} length=lr.L;}
 let machining=a.remove(0);
 if !fixed {if a.len()==0 {fail(length_error);} length=integer(a.remove(0),length_error);}
 if !(machining in ["N","HT","ST","Z"]) {fail("Hole machining must be N, HT, ST or Z");}
 if !fixed && (length<lim.length_min || length>lim.length_max) {fail("Length must be 20 to 980 mm in 1 mm steps");}
 let holes=hole_positions(t, machining, a, length, lr, lim, md, fixed);
 let p=#{L:g(length)+" mm",holes:holes.len(),mode:0,end_m:end,end_count:ec};
 if machining=="HT" {p.mode=1;} if machining=="ST" {p.mode=2;} if machining=="Z" {p.mode=3;}
 for i in 0..lim.K_max {let x=if i<holes.len() {holes[i]} else {length/2.0};p["x"+g(i+1)]=g(x)+" mm";}
 let desc=`MISUMI square rack ${code}; pressure angle ${lim.pressure_angle} degrees; tooth root form (appearance, approximate); nominal dimensions; hardened=${t.hardened}`;
 let material=if t.stainless==1 {"Stainless steel"} else {"Structural or carbon steel; black oxide"};
 #{configuration:typ+g(md)+(if md.to_float()==md.to_float().floor() {".0"} else {""}),parameters:p,properties:#{part_number:code,description:desc,material:material,surface:""},support:#{type:typ,section:g(md)+"/"+g(t.stainless),holes:holes,L:length,machining:machining,end_thread:end,both:ec==2}}
}
fn fields(configuration,parameters) { #{raw:configuration} }
