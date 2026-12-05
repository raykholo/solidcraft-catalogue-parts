// Dimensions are read only from exported catalogue tables.
fn resolve(f) {
    if "raw" in f || ("zero" in f && f.zero != "") { return refuse("invalid", "Expected E-LBB, E-LBBF, E-LBBK or E-LBBH followed by a catalogue bore and optional L (double); no UU, plating or opposite-counterbore options are offered"); }
    let shape = if !("shape" in f) || f.shape == "" { "straight" } else if f.shape == "F" { "round" } else if f.shape == "K" { "square" } else { "compact" };
    let dr = f.dr.to_int();
    let r = table("dimensions", shape + "-" + dr);
    if r == () { return refuse("invalid", "Bore size is not offered for this ball-bushing family"); }
    let dbl = "length" in f && f.length == "L";
    let typ = "E-LBB" + (if shape == "straight" { "" } else { f.shape });
    let code = typ + dr + (if dbl { "L" } else { "" });
    let info = table("codes", code);
    let fl = ();
    if shape != "straight" {
        fl = #{H:r.H,T:r.T,d:r.d,d1:r.d1,t:r.t};
        if shape == "compact" { fl.A=r.A; fl.F=r.F; fl.width=r.width; }
        else { fl.pcd=r.pcd; if shape=="square" { fl.W=r.sq_w; } }
    }
    let gr=();
    if shape=="straight" { gr=#{B:r.B,B_tol:r.B_tol,W:r.W,D1:r.D1}; }
    let facts=#{code:code,typ:typ,family:shape,series:"ball",dr:dr,D:r.D,D_tol:r.D_tol,L:r.L,L_tol:[r.L_tol,-r.L_tol],dr_tol:[0,r.dr_tol],plated:true,double:dbl,counterbore:if shape=="straight" { "-" } else { "opposite" },layout:"standard",x0:0,page:r.page,grooves:gr,flange:fl};
    #{configuration:"dimensions-"+shape+"-"+dr,parameters:#{double:if dbl {1} else {0}},properties:#{part_number:code,description:info.description,material:info.material,facts:facts},provenance:#{source:r.source,page:r.page}}
}
fn fields(configuration,p) {
    let bits=configuration.split("-");
    let s=bits[1];
    #{shape:if s=="straight" { "" } else if s=="round" { "F" } else if s=="square" { "K" } else { "H" },dr:parse_int(bits[2]),length:if p.double==1 { "L" } else { "" }}
}
