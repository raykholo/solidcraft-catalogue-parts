fn resolve(fields) {
 if "raw" in fields { return refuse("invalid", "Expected a catalogue set with integer length or a B single block; unsupported alterations are refused"); }
 let key=fields.size.to_string(); let d=table("dimensions",key);
 if d==() { return refuse("invalid","Size is not in this family catalogue table"); }
 let block= !("length" in fields); let length=if block {0} else {fields.length};
 if !block && (length<d.min_length || length>d.max_length) {return refuse("invalid","Rail length is outside the catalogue range");}
 let holes=0;
 if !block {
  for n in 2..68 {
   let r=table("lengths",key+"-"+n.to_string());
   if r!=() && length>=r.lo && length<=r.hi {holes=n;}
  }
  if holes==0 {return refuse("invalid","Rail length has no unique catalogue mounting-hole interval");}
 }
 let end=if block {0.0} else {(length-(holes-1)*d.P)/2.0};
 let suffix=if block {"-block"} else {"-set"};
 let param_length=if block {d.min_length} else {length};
 let param_holes=if block {2} else {holes};
 let params=#{length:param_length.to_string()+" mm",holes:param_holes.to_string(),end:end.to_string()+" mm"};
 let properties=#{part_number:code_template(fields),material:"carbon steel",size:key,block_only:block,length:length,holes:holes,end:end,description:"MISUMI Economy catalogue envelope. Channel and flange outline (appearance, approximate)."};
 #{configuration:key+suffix, parameters:params, properties:properties}
}

fn fields(configuration, parameters) {
 let tokens=configuration.split("-");
 let size=parse_int(tokens[0]);
 if tokens[1]=="block" { return #{size:size}; }
 #{size:size,length:parse_int(parameters.length.split(" ")[0])}
}
