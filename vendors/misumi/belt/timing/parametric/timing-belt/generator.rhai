// All catalogue values and descriptions come from cited package tables.
fn digits(s) {
    if s == "" { return false; }
    for c in s.chars() { if !"0123456789".contains(c) { return false; } }
    true
}
fn no_match(raw) {
    "Expected catalogue endless belt code; open-ended belts and additional options are unsupported"
}
fn resolve(fields) {
    let code = fields.raw.to_upper();
    let row = table("codes", code);
    if row == () {
        // Classify valid grammar independently of table membership.
        let prefixes = ["C-HTBN", "C-TTBN", "C-TBN"];
        let profiles = ["S2M","S3M","S5M","S8M","H3M","H5M","H8M","MXL","XL","L","H","T5","T10"];
        for prefix in prefixes {
            if !code.starts_with(prefix) { continue; }
            let tail = code.sub_string(prefix.len());
            for profile in profiles {
                if classify_profile(tail, profile, prefix) { return; }
            }
        }
        return refuse("invalid", no_match(code));
    }
    #{configuration: code, parameters: #{}, properties: #{part_number: code,
      description: row.description, material: "Chloroprene rubber; glass fiber core", surface: ""}}
}
fn fields(configuration, parameters) { #{raw: configuration} }

fn classify_profile(tail, profile, prefix) {
                let pos = tail.index_of(profile);
                if pos < 1 { return false; }
                let number = tail.sub_string(0, pos);
                let suffix = tail.sub_string(pos + profile.len());
                let sep = ""; if suffix.starts_with("-") { sep = "-"; suffix = suffix.sub_string(1); }
                if !digits(number) || !digits(suffix) { return false; }
                let expected = "C-HTBN";
                if ["MXL","XL","L","H"].contains(profile) { expected = "C-TBN"; }
                if ["T5","T10"].contains(profile) { expected = "C-TTBN"; }
                if prefix != expected || (prefix == "C-TBN" && sep != "") || (prefix != "C-TBN" && sep != "-") {
                    return refuse("invalid", "Incorrect type prefix or width separator for profile");
                }
                if table("lengths", profile + ":" + number) == () { return refuse("invalid", "Belt number not listed in cited catalogue pages"); }
                return refuse("invalid", "Nominal width not listed for profile");
    false
}
