// Catalogue-only resolver. Refusals follow Python's order and wording.
fn resolve(f) {
    if f.raw != () || !["20","25","30"].contains(f.size) {
        refuse("invalid", "Expected a non-interchangeable AG matched set: AG25C1R220/R220ZAPI; precision P and preload Z0/ZA/ZB required");
    }
    let model="AG"+f.size+f.load;
    let b=table("blocks",model);
    if b == () { refuse("invalid", `${model} has no dimension row on catalogue p.210`); }
    if f.special || f.xe || f.ye { refuse("not_modelled","Special E blocks or rails require customer-specific dimensions"); }
    if f.opt != () { refuse("not_modelled","Dust protection, E2, SE and RC accessories are not implemented"); }
    if f.blocks > 1 { refuse("not_modelled","Only one crossing block is supported; multi-block axis arrangements require an assembly layout"); }
    if f.blocks < 1 { refuse("invalid","The number of blocks per rail must be positive"); }
    let r=table("rails",f.size);
    for axis in ["X","Y"] {
        let length=if axis=="X" {f.xl} else {f.yl};
        if length < r.min_length.to_float() || length > r.max_length.to_float() {
            refuse("invalid",`${axis} rail length must be within the catalogue 100..1200 mm range`);
        }
        let holes=(length-2.0*r.Es.to_float())/r.P.to_float()+1.0;
        if holes < 1.0 || (holes-holes.round()).abs() > 0.00000001 {
            refuse("not_modelled",`${axis} rail needs a nonstandard end distance; only catalogue Es is supported`);
        }
    }
    let code="AG"+f.size+f.load+f.blocks.to_string()+f.xm+f.xl.to_int().to_string()+"/"+f.ym+f.yl.to_int().to_string()+f.pre+"P"+f.rails;
    #{configuration:model+"-"+f.xm+f.ym,
      parameters:#{x_length:f.xl.to_string()+" mm",y_length:f.yl.to_string()+" mm",
                   preload_index:["Z0","ZA","ZB"].index_of(f.pre).to_string(),
                   rail_count:(["I","II","III","IV"].index_of(f.rails)+1).to_string()},
      properties:#{part_number:code,model:model,x_mount:f.xm,y_mount:f.ym,preload:f.pre,rails:f.rails,
        material:"Steel",description:"HIWIN AG angle linear guideway matched set. Two perpendicular rails and one crossing block, catalogue envelopes and mounting holes. Ball grooves, block outline, seals, caps, grease fittings, preload and accuracy effects are not modelled (appearance, approximate)."}}
}
fn fields(configuration,parameters) {
    let model=configuration.sub_string(0,5);
    let mounts=configuration.sub_string(6);
    let xs=parameters.x_length.to_string(); xs.replace(" mm", "");
    let ys=parameters.y_length.to_string(); ys.replace(" mm", "");
    #{size:model.sub_string(2,2),load:model.sub_string(4,1),blocks:1,xm:mounts.sub_string(0,1),ym:mounts.sub_string(1,1),
      xl:parse_float(xs),yl:parse_float(ys),
      special:false,xe:false,ye:false,pre:["Z0","ZA","ZB"][parse_int(parameters.preload_index.to_string())],precision:"P",
      rails:["I","II","III","IV"][parse_int(parameters.rail_count.to_string())-1],opt:()}
}
