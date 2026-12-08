"""Table-driven SHS envelope export; the editable form uses the same feature pattern."""
from runtime.table import read_csv
from . import table

MAX_BLOCKS = 4  # the block steps are copied per block (a step group cannot repeat); catalogue.py refuses more

def describe(gen):
 def optional(name,values,default=''):
  return {'optional':[{'field':name,'enum':values}],'default':{name:default}}
 data={}
 for name,key in [('blocks','key'),('rails','size')]:
  rs=read_csv(gen.dir/'data'/f'{name}.csv'); cols=list(rs[0]); text={'key','size','type','M','S','source','page','status'}
  data[name]=table({k:'text' if k in text else 'number' for k in cols},(['size','type'] if name=='blocks' else [key]),cols,[[r[k] for k in cols] for r in rs])
 rs=read_csv(gen.dir/'data'/'options.csv')
 # Block length with its end seals comes from the option tables (A1-521/543): key size, type, QZ and seal symbol.
 data['options']=table({'size':'text','type':'text','qz':'text','seal':'text','L':'number'},['size','type','qz','seal'],['size','type','qz','seal','L'],
  [[r['size'],r['type'],'QZ' if r['symbol'].startswith('QZ') else '',r['symbol'][2:] if r['symbol'].startswith('QZ') else r['symbol'],r['L']] for r in rs])
 grammar=[{'lit':'SHS'},{'field':'size','enum':['15','20','25','30','35','45','55','65']},{'field':'type','enum':['LC','LV','LR','C','V','R']},
  {'optional':[{'field':'n','int':{'min':0,'max':9999}}],'default':{'n':1}},optional('qz',['QZ']),optional('seal',['KKHH','DDHH','ZZHH','SSHH','UU','SS','DD','ZZ','KK']),optional('pre',['C0','C1']),optional('bm',['M']),
  {'optional':[{'lit':'+'},{'field':'length','int':{'min':0,'max':99999}},{'lit':'L'},optional('acc',['UP','SP','H','P']),optional('tape',['Z']),optional('joint',['T']),optional('rm',['M']),optional('parallel',['-IV','-III','-II','-I']),optional('tap',['K','W'])],
   'default':{'length':0,'acc':'','tape':'','joint':'','rm':'','parallel':'','tap':''}}]
 variables=[('code','code_in'),('holes','length > 0 ? floor((length-2*r.Es)/r.P)+1 : 0'),('end','length > 0 ? (length-(holes-1)*r.P)/2 : 0'),('cx','length/2-(n-1)*(o.L+10)/2'),('depth','tap == "W" ? r.HR : r.hT'),('limit','rm == "M" ? r.stainless_max : r.max_length')]
 rules=[('n > %d' % MAX_BLOCKS,'More than %d blocks per rail is not modelled' % MAX_BLOCKS),('joint != ""','Jointed rail geometry is not dimensioned in the supplied pages'),('(bm != "" || rm != "") && size != "15" && size != "20" && size != "25"','Stainless SHS is printed only for sizes 15–25'),('n < 1','Block count must be positive'),('length <= 0 && (n < 1 || n > 1)','Without a rail length only a single block is supported'),('length > limit','Rail length exceeds printed maximum'),('length > 0 && length < 2*r.Es','Rail too short for recommended end distances'),('length > 0 && n*o.L+(n-1)*10 > length','Blocks do not fit on the rail with illustration spacing'),('tap != "" && (acc == "SP" || acc == "UP")','Tapped rail is available only through precision grade P'),('tap == "W" && size != "15" && size != "20"','W tapped rail exists only for SHS15/20')]
 steps=[]
 def add(cmd,params,when=None):
  x=dict(command=cmd,params=params)
  if when:x['when']=when
  steps.append(x)
 def T(s):return '${'+s+'}'
 def plane(z):return dict(origin=[0,0,z],x_dir=[1,0,0],y_dir=[0,1,0])
 add('solid.box',dict(length=T('length'),width=T('r.WR'),height=T('r.HR'),corner=[0,T('-r.WR/2'),0],operation='new',body_name='Rail',name='Rail'),'length > 0')
 for tap in (False,True):
  cond='length > 0 && tap '+('!=' if tap else '==')+' ""';name='Rail hole'
  add('sketch.create',dict(plane=plane(0 if tap else T('r.HR')),name=name),cond)
  add('sketch.point',dict(point=[T('end'),0]),cond);add('sketch.finish',{},cond)
  p=dict(sketch=name)
  p.update(dict(thread=T('r.S'),depth=T('depth'),targets=['Rail']) if tap else dict(diameter=T('r.d'),type='counterbore',cb_diameter=T('r.D'),cb_depth=T('r.h')))
  p['name']='Rail hole 1'
  add('solid.hole',p,cond)
 add('solid.pattern.rectangular',dict(features=['Rail hole 1'],dir1=[1,0,0],count1=T('holes'),spacing1=T('r.P'),name='Rail holes'),'length > 0 && holes > 1')
 for i in range(MAX_BLOCKS):
  nm=f'Block {i+1}'; w=f'n > {i}'; cx=f'(cx+{i}*(o.L+10))'
  add('solid.box',dict(length=T('o.L'),width=T('b.W'),height=T('b.H-b.H1'),corner=[T(cx+'-o.L/2'),T('-b.W/2'),T('b.H1')],operation='new',body_name=nm,name=nm),w)
  add('solid.box',dict(length=T('o.L+2'),width=T('r.WR'),height=T('r.HR-b.H1'),corner=[T(cx+'-o.L/2-1'),T('-r.WR/2'),T('b.H1')],operation='cut',targets=[nm],name=f'{nm} channel (appearance, approximate)'),w)
  add('sketch.create',dict(plane=plane(T('b.H')),name=f'{nm} holes'),w)
  for x in ('-b.C/2','b.C/2'):
   for y in ('-b.B/2','b.B/2'):add('sketch.point',dict(point=[T(cx+'+'+x if not x.startswith('-') else cx+x),T(y)]),w)
  add('sketch.finish',{},w);add('solid.hole',dict(sketch=f'{nm} holes',thread=T('b.M'),depth=T('b.M_depth'),targets=[nm],name=f'{nm} mounting threads'),w)
 add('component.metadata.set',dict(component=T('code'),part_number=T('code'),description='THK SHS catalogue envelope. Outline and rail channel (appearance, approximate). Not made or endorsed by THK.'))
 add('document.metadata.set',dict(values=dict(part_number=T('code'))))
 return {'package':{'grammar':{'alternatives':[grammar],'refuse':'Expected a printed SHS block or assembly model number'},'tables':data,'lookups':[{'table':'blocks','as':'b','key':{'size':'size','type':'type'},'missing':'Size and block type absent from the SHS dimensional tables'},{'table':'rails','as':'r','key':{'size':'size'},'missing':'Size absent from SHS rail table'},{'table':'options','as':'o','key':{'size':'size','type':'type','qz':'qz','seal':'seal'},'missing':'Seal option not printed for this size and block type in A1-521/543'}],'vars':[{'name':n,'expr':e} for n,e in variables],'rules':[{'when':c,'refuse':m} for c,m in rules],'steps':steps,'insert':{'component':T('code')}},'dimension_vars':['length','holes','end']}
