# MISUMI Economy ball splines: threaded tapped, straight and round flange

All sizes and end selections in the threaded-tapped tables on catalogue page 504 are
read from `data/sizes.csv`. Each row cites S1 and its individual page. Straight
and round flange nuts share this end family. The generated shaft and nuts are
separate bodies. NTW adds a second nut and NKR records nickel treatment.

Codes use the printed order: type and diameter, total length, then end fields.
See `codes.txt` for every size and rejection messages. Unknown sizes, lengths,
end selections, missing fields, duplicate alterations and unsupported machining
alterations are refused. Lengths and end lengths are integer millimetres.

The spline is a nominal envelope: no undimensioned groove count or depth is
invented. Tracks, keys, seals and lubrication details are omitted. Nut location
and plating appearance are approximate. They are not dimension checked.

`src/check.py` measures each catalogue envelope, step and hole selection.
`parametric/` supplies the same envelope as native parameter driven geometry,
configuration tables, field templates and Rhai ordering logic. CI must run
its unchanged faithfulness verdict before equivalence is claimed.

Only the supplied MISUMI catalogue was used. No manufacturer CAD, logo or
photograph is included. Spec results, preview and independent review remain
pending; this family is not yet Checked.

See the parent spline README for the coarse-pitch engagement limitation and
the publication gate. No manufacturer guarantee or manufacturing fit is claimed.
