fn resolve(f) {
 if f.raw != () { return refuse("invalid", "Expected SR25W2UUC0+1240LYP; no rail-only form is printed"); }
 let key=f.size+f.type;
 let L=table("blocks",key,"L");
 if L == () { return refuse("invalid","Unlisted SR size/block type"); }
 L=table("options",key+f.seal,"L");
 if L == () {return refuse("invalid","SR size/block type has no published "+f.seal+" block length in the supplied option tables");}
 let len=0; if f.length != () { len=f.length; }
 let n=1; if f.n != () {n=f.n;}
 if n<1 {return refuse("invalid","Block count must be positive");}
 if len==0 && n!=1 {return refuse("invalid","A standalone block has count one; supply a rail length for a set");}
 let sm=parse_float(table("rails",f.size,"stainless_max").to_string());
 if f.bm != () && sm==0.0 {return refuse("invalid","Stainless block is not listed for this size");}
 if f.rm != () && sm==0.0 {return refuse("invalid","Stainless rail is not listed for this size");}
 let maximum=parse_float(table("rails",f.size,"maximum").to_string()); if f.rm != () { maximum=sm; }
 if len>maximum {return refuse("invalid","Rail exceeds published maximum length");}
 if f.joint != () {return refuse("invalid","Jointed rail dimensions require THK consultation; not modelled");}
 if f.y != () && f.size!="15" && f.size!="25" {return refuse("invalid","Y applies only to SR15 and SR25");}
 if len>0 && f.size=="25" && f.y==() && f.tap==() {return refuse("invalid","SR25 no-symbol M5 rail hole dimensions are not supplied; use Y");}
 if f.size=="15" && f.y!=() && f.tap==() {return refuse("invalid","SR15 Y M4 rail hole dimensions are not supplied");}
 let tap="R"; if f.tap!=() {tap=f.tap;}
 if tap!="R" {
  if parse_int(f.size)>55 || (tap=="W" && f.size!="15" && f.size!="20") {return refuse("invalid","Tapped rail type unavailable for this size");}
  if f.prec=="SP" || f.prec=="UP" {return refuse("invalid","Tapped rails require precision or lower accuracy");}
 }
 if len>0 && len<n*parse_float(L.to_string()) {return refuse("invalid","Blocks do not fit on rail");}
 let pitch=parse_float(table("rails",f.size,"P").to_string()); let E=parse_float(table("rails",f.size,"Es").to_string());
 if len>0 && len<2.0*E {return refuse("invalid","Rail too short for mounting holes");}
 let mode="block"; if len>0 {mode="set";}
 let material="steel"; if f.bm!=() {material="stainless steel";}
 let code="SR"+f.size+f.type+n.to_string()+f.seal;
 for opt in [f.pre,f.bm] {if opt!=() {code+=opt;}}
 if len>0 {code+="+"+len.to_string()+"L"; for opt in [f.y,f.prec,f.joint,f.rm] {if opt!=() {code+=opt;}} if f.rails!=() {code+="-"+f.rails;} if f.tap!=() {code+=f.tap;} }
 let config=key+"-"+mode+"-"+tap;
 let rowno=0;
 if config=="15W-block-R" {rowno=0;}
 if config=="15W-set-R" {rowno=1;}
 if config=="15W-set-K" {rowno=2;}
 if config=="15W-set-W" {rowno=3;}
 if config=="15V-block-R" {rowno=4;}
 if config=="15V-set-R" {rowno=5;}
 if config=="15V-set-K" {rowno=6;}
 if config=="15V-set-W" {rowno=7;}
 if config=="15TB-block-R" {rowno=8;}
 if config=="15TB-set-R" {rowno=9;}
 if config=="15TB-set-K" {rowno=10;}
 if config=="15TB-set-W" {rowno=11;}
 if config=="15SB-block-R" {rowno=12;}
 if config=="15SB-set-R" {rowno=13;}
 if config=="15SB-set-K" {rowno=14;}
 if config=="15SB-set-W" {rowno=15;}
 if config=="20W-block-R" {rowno=16;}
 if config=="20W-set-R" {rowno=17;}
 if config=="20W-set-K" {rowno=18;}
 if config=="20W-set-W" {rowno=19;}
 if config=="20V-block-R" {rowno=20;}
 if config=="20V-set-R" {rowno=21;}
 if config=="20V-set-K" {rowno=22;}
 if config=="20V-set-W" {rowno=23;}
 if config=="20TB-block-R" {rowno=24;}
 if config=="20TB-set-R" {rowno=25;}
 if config=="20TB-set-K" {rowno=26;}
 if config=="20TB-set-W" {rowno=27;}
 if config=="20SB-block-R" {rowno=28;}
 if config=="20SB-set-R" {rowno=29;}
 if config=="20SB-set-K" {rowno=30;}
 if config=="20SB-set-W" {rowno=31;}
 if config=="25W-block-R" {rowno=32;}
 if config=="25W-set-R" {rowno=33;}
 if config=="25W-set-K" {rowno=34;}
 if config=="25V-block-R" {rowno=35;}
 if config=="25V-set-R" {rowno=36;}
 if config=="25V-set-K" {rowno=37;}
 if config=="25TB-block-R" {rowno=38;}
 if config=="25TB-set-R" {rowno=39;}
 if config=="25TB-set-K" {rowno=40;}
 if config=="25SB-block-R" {rowno=41;}
 if config=="25SB-set-R" {rowno=42;}
 if config=="25SB-set-K" {rowno=43;}
 if config=="30W-block-R" {rowno=44;}
 if config=="30W-set-R" {rowno=45;}
 if config=="30W-set-K" {rowno=46;}
 if config=="30V-block-R" {rowno=47;}
 if config=="30V-set-R" {rowno=48;}
 if config=="30V-set-K" {rowno=49;}
 if config=="30TB-block-R" {rowno=50;}
 if config=="30TB-set-R" {rowno=51;}
 if config=="30TB-set-K" {rowno=52;}
 if config=="30SB-block-R" {rowno=53;}
 if config=="30SB-set-R" {rowno=54;}
 if config=="30SB-set-K" {rowno=55;}
 if config=="35W-block-R" {rowno=56;}
 if config=="35W-set-R" {rowno=57;}
 if config=="35W-set-K" {rowno=58;}
 if config=="35V-block-R" {rowno=59;}
 if config=="35V-set-R" {rowno=60;}
 if config=="35V-set-K" {rowno=61;}
 if config=="35TB-block-R" {rowno=62;}
 if config=="35TB-set-R" {rowno=63;}
 if config=="35TB-set-K" {rowno=64;}
 if config=="35SB-block-R" {rowno=65;}
 if config=="35SB-set-R" {rowno=66;}
 if config=="35SB-set-K" {rowno=67;}
 if config=="45W-block-R" {rowno=68;}
 if config=="45W-set-R" {rowno=69;}
 if config=="45W-set-K" {rowno=70;}
 if config=="45TB-block-R" {rowno=71;}
 if config=="45TB-set-R" {rowno=72;}
 if config=="45TB-set-K" {rowno=73;}
 if config=="55W-block-R" {rowno=74;}
 if config=="55W-set-R" {rowno=75;}
 if config=="55W-set-K" {rowno=76;}
 if config=="55TB-block-R" {rowno=77;}
 if config=="55TB-set-R" {rowno=78;}
 if config=="55TB-set-K" {rowno=79;}
 if config=="70T-block-R" {rowno=80;}
 if config=="70T-set-R" {rowno=81;}
 if config=="85T-block-R" {rowno=82;}
 if config=="85T-set-R" {rowno=83;}
 if config=="100T-block-R" {rowno=84;}
 if config=="100T-set-R" {rowno=85;}
 #{configuration:key+"-"+mode+"-"+tap,parameters:#{block_length:parse_float(L.to_string()),rowno:rowno,length:if len>0 {len} else {1000},blocks:n},
 properties:#{part_number:code,description:"THK SR catalogue envelope; channel and outline (appearance, approximate). Not made or endorsed by THK.",material:material}}
}
