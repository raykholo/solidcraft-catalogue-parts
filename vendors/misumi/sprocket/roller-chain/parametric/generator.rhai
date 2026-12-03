// Tables are emitted from the cited source rows by build.py.
fn resolve(fields) {
    let n = fields.number.to_upper();
    let r = table("sizes", n);
    if r == () { refuse("invalid", "Chain number is not listed for this type"); }
    let count = 1;
    if r.joint.to_string() != "1" {
        count = parse_int(fields.links);
        let lo = parse_int(r.minimum.to_string());
        let hi = parse_int(r.maximum.to_string());
        let step = parse_int(r.step.to_string());
        if r.attached.to_string() == "1" && count != lo {
            refuse("invalid", "Attachment chains are offered only in the printed fixed link count");
        }
        if count < lo || count > hi || count % step != 0 {
            refuse("invalid", "Link count must be in the printed range and in two-link increments; No.25 is fixed at 240");
        }
    }
    #{configuration: n, parameters: #{links: count}}
}

// Match Python's diagnostics for malformed codes, including a count on a joint.
fn no_match(raw) {
    let code = raw.trim().to_upper();
    let pieces = code.split("-");
    let joint_shape = pieces.len() == 4;
    if joint_shape { joint_shape = pieces[0] == "E" && pieces[1] == "JNT"; }
    if joint_shape {
        let tail = pieces[2];
        let joint_kind = tail.starts_with("L") || tail.starts_with("T");
        if tail.len() >= 3 && joint_kind {
            let number = tail.sub_string(1);
            let known = ["25", "35", "40", "50", "60", "80", "06B", "08B", "10B", "16B", "20B"];
            let digits = pieces[3];
            let numeric = digits.len() > 0;
            for c in digits.chars() {
                let outside_digits = c < '0' || c > '9';
                if outside_digits { numeric = false; }
            }
            if known.contains(number) && numeric {
                if table("sizes", number) == () { return "Chain number is not listed for this type"; }
                return "Joint links do not take a link count";
            }
        }
    }
    "Expected C-CHE<number>-<links>, C-CHEL/T<number>-<links> or E-JNT-L/T<number>; offset and other options are unsupported"
}
