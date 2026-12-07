fn resolve(f) {
 if "raw" in f { return refuse("invalid", "Invalid SHS model number"); }
 let b=table("blocks",f.size.to_string()+f.type);
 if b==() { return refuse("invalid","Size and block type absent from the SHS dimensional tables"); }
 let symbol=if "qz" in f {"QZ"} else {""};
 if "seal" in f {symbol+=f.seal;}
 let option=table("options",f.size.to_string()+f.type+":"+symbol);
 if option==() {return refuse("not_modelled","Option "+(if symbol=="" {"(missing)"} else {symbol})+" is not printed for SHS"+f.size.to_string()+f.type+" in A1-521/543");}
 b.L=option.L;
 if "joint" in f { return refuse("not_modelled","Jointed rail geometry is not dimensioned in the supplied pages"); }
 if (("bm" in f)||("rm" in f)) && ![15,20,25].contains(f.size) { return refuse("invalid","Stainless SHS is printed only for sizes 15–25"); }
 let r=table("rails",f.size.to_string()); let n=if "n" in f {f.n}else{1};
 if n<1 {return refuse("invalid","Block count must be positive");}
 let L=if "length" in f {f.length}else{0};let holes=1;let e=0.0;
 if L==0 && n!=1 {return refuse("invalid","Without a rail length only a single block is supported");}
 if L>0 {
  let lim=if "rm" in f {r.stainless_max}else{r.max_length};
  if L>lim {return refuse("invalid","Rail length exceeds printed maximum "+lim.to_string()+" mm");}
  if L<2*r.Es {return refuse("invalid","Rail too short for recommended end distances");}
  holes=((L-2.0*r.Es)/r.P).floor().to_int()+1;e=(L-(holes-1)*r.P)/2.0;
  if n*b.L+(n-1)*10>L {return refuse("invalid","Blocks do not fit on the rail with illustration spacing");}
 }
 let tap="tap" in f;
 if tap && ("acc" in f) && ["SP","UP"].contains(f.acc) {return refuse("invalid","Tapped rail is available only through precision grade P");}
 if tap && f.tap=="W" && ![15,20].contains(f.size) {return refuse("invalid","W tapped rail exists only for SHS15/20");}
 let on=if L>0{1}else{0};let t=if tap{on}else{0};let bore=if tap{0}else{on};let pat=if holes>1{1}else{0};
 let p=#{length:if L>0{L}else{1240},blocks:n,holes:if holes>1{holes}else{2},end:e,WR:r.WR,HR:r.HR,P:r.P,d:r.d,D:r.D,h:r.h,H:b.H,H1:b.H1,W:b.W,L:b.L,B:b.B,C:b.C,depth:b.M_depth,"thread":b.M,rail_thread:r.S,tap_depth:if tap && f.tap=="W"{r.HR}else{r.hT},rail_on:on,tapped:t,block_pattern:if n>1{1}else{0},hole_pattern:pat,bore_on:bore,bore_pattern:bore*pat,tap_on:t,tap_pattern:t*pat};
 #{configuration:"model",parameters:p}
}
