// Trigonometry for generator scripts. SolidCraft's generator engine registers no sin, cos, tan, asin or atan (it
// would need a deterministic maths implementation, so results never depend on the platform's libm). These use only
// + - * / sqrt round and loops, so every host gives the same result. A script that needs them carries this file at
// its end, verbatim (tools/test-rhai-trig checks the copies). Within 4 units in the last place of Python's math (tan 8: a ratio of two); tools/test-rhai-trig compares
// them with Python's math over the argument ranges generators use.

// x = k*(pi/2) + r with |r| <= pi/4; returns [r, k mod 4]. pi/2 in four parts (fdlibm's pio2_1, pio2_2, pio2_3, pio2_3t; the first three
// have trailing zero bits, so k times them is exact for |k| below 2^20).
fn trig_reduce(x) {
    let k=(x*0.6366197723675814).round();
    let r=(((x-k*1.5707963267341256)-k*6.077100506303966e-11)-k*2.0222662487111665e-21)-k*8.4784276603689e-32;
    let q=k.to_int()%4;
    if q<0 {q+=4;}
    [r,q]
}
fn trig_sin_r(r) {   // Taylor series to r^21 / 21!: |r| <= pi/4
    let r2=r*r;let t=r;let s=r;
    for n in 1..11 {t=-t*r2/((2*n)*(2*n+1)).to_float();s+=t;}
    s
}
fn trig_cos_r(r) {   // to r^22 / 22!
    let r2=r*r;let t=1.0;let s=1.0;
    for n in 1..12 {t=-t*r2/((2*n-1)*(2*n)).to_float();s+=t;}
    s
}
fn m_sin(x) {
    let rq=trig_reduce(x.to_float());let r=rq[0];let q=rq[1];
    if q==0 {trig_sin_r(r)} else if q==1 {trig_cos_r(r)} else if q==2 {-trig_sin_r(r)} else {-trig_cos_r(r)}
}
fn m_cos(x) {
    let rq=trig_reduce(x.to_float());let r=rq[0];let q=rq[1];
    if q==0 {trig_cos_r(r)} else if q==1 {-trig_sin_r(r)} else if q==2 {-trig_cos_r(r)} else {trig_sin_r(r)}
}
fn m_tan(x) {
    let rq=trig_reduce(x.to_float());let r=rq[0];let q=rq[1];
    let s=trig_sin_r(r);let c=trig_cos_r(r);
    if q==0 || q==2 {s/c} else {-c/s}
}
fn m_atan(x) {
    let t=x.to_float();let sign=1.0;
    if t<0.0 {t=-t;sign=-1.0;}
    let base=0.0;
    if t>1.0 {t=1.0/t;base=1.5707963267948966;}
    // atan(t) = 2 atan(t / (1 + sqrt(1 + t^2))), twice: |t| <= tan(pi/16) < 0.2, then the series to t^41.
    let u=t/(1.0+(1.0+t*t).sqrt());
    u=u/(1.0+(1.0+u*u).sqrt());
    let u2=u*u;let p=u;let s=u;
    for n in 1..21 {p=-p*u2;s+=p/(2*n+1).to_float();}
    let a=4.0*s;
    if base>0.0 {a=(base-a)+6.123233995736766e-17;}
    sign*a
}
fn m_asin(x) {
    let v=x.to_float();
    if v>1.0 || v< -1.0 {throw "asin of "+v.to_string()+" is outside -1..1";}
    if v==1.0 {return 1.5707963267948966;}
    if v== -1.0 {return -1.5707963267948966;}
    m_atan(v/((1.0-v)*(1.0+v)).sqrt())
}
fn m_acos(x) {
    let v=x.to_float();
    if v>1.0 || v< -1.0 {throw "acos of "+v.to_string()+" is outside -1..1";}
    // half-angle forms away from 0, where pi/2 - asin(v) would cancel digits
    if v>0.5 {let h=(1.0-v)/2.0;return 2.0*m_asin(h.sqrt());}
    if v< -0.5 {let h=(1.0+v)/2.0;let a=3.141592653589793-2.0*m_asin(h.sqrt());return a+1.2246467991473532e-16;}
    let a=1.5707963267948966-m_asin(v);
    a+6.123233995736766e-17
}
