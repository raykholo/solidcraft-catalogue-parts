// PG ordering fields and row resolution. Refusals follow the Python parser's order.
fn resolve(f) {
    if "raw" in f { refuse("invalid", "unsupported PG ordering code or option"); }
    if f.eblock || f.erail { refuse("invalid", "special blocks and rails require unpublished custom dimensions"); }
    let r = table("rails", f.size);
    if r == () { refuse("invalid", "PG sizes are 20, 25, 30, 35, 45, 55"); }
    if f.rm != "R" { refuse("invalid", "bottom-mounted T rail is not supported pending drawing verification"); }
    if !("strips" in f) { refuse("invalid", "specify the number of rails with magnetic strip"); }
    if f.strips.len() > f.rails.len() { refuse("invalid", "magnetic-strip rails exceed rails per axis"); }
    if "opt" in f {
        let o = f.opt.to_upper();
        let message = "only standard S sensor with cable 01-25 m, connector 0-8 and cable type 10/11 is supported; external sensors, displays, translators and dust/lubrication options are not modelled";
        if o.len() != 7 || !o.starts_with("S+") { refuse("invalid", message); }
        let digits = "0123456789";
        if !digits.contains(o.sub_string(2,1)) || !digits.contains(o.sub_string(3,1)) || !"012345678".contains(o.sub_string(4,1)) || !(o.sub_string(5,2) in ["10", "11"]) { refuse("invalid", message); }
        let cable = o.sub_string(2,2).parse_int();
        if cable < 1 || cable > 25 { refuse("invalid", message); }
    }
    let b = table("blocks", `PGH${f.kind}-${f.load}${f.mount}-${f.size}`);
    if b == () { refuse("invalid", "block type, size or mounting is not in PG dimension tables"); }
    if f.n > 99 { refuse("invalid", "at most 99 blocks are supported"); }
    if f.sensors < 1 || f.sensors > f.n { refuse("invalid", "sensor block count must be between one and total block count"); }
    let es = r.Es.to_float(); let pitch = r.P.to_float();
    if f.length < 2.0*es || f.length > table("params", "max_len", "value").to_float() { refuse("invalid", "rail length outside supported measurement span"); }
    let holes = ((f.length-2.0*es)/pitch).floor()+1.0;
    let e = (f.length-(holes-1.0)*pitch)/2.0;
    if (e-es).abs()>0.000001 { refuse("invalid", "only standard end distance E is supported; length must equal (holes-1)P+2E"); }
    if f.n.to_float()*b.L.to_float()+(f.n-1).to_float()*10.0 > f.length { refuse("invalid", "blocks and illustration gaps do not fit on rail"); }
    #{ configuration: `PGH${f.kind}-${f.load}${f.mount}-${f.size}`, parameters: #{length: `${f.length} mm`, blocks: `${f.n}`, sensor_blocks: `${f.sensors}`} }
}
fn describe(f) { "HIWIN PG positioning guideway" }
