from runtime.check import Rows, run_measure

def check(part,sc,out):
    m=run_measure(sc,[{'command':'inspect.measure','params':{}}],out,'separator')[0]
    R=Rows();src=part.row['source']+' '+part.row['page']
    R.eq('one separator',1,m['body_count'],src)
    if part.row['dimensioned']:
        bb=m['bodies'][0]['bbox']
        for i,key in enumerate(['foot_width','thickness','height']):
            R.num(key,part.row[key],bb['max'][i]-bb['min'][i],0.005,src)
    return R
