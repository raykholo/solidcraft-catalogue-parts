"""Build one model with table configurations and optional accessory suppression."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[4]))
from vendors.misumi.cable.carrier import Carrier, table, commands, accessory_rules
from runtime.parametric.kit import build_model
PKG=HERE/'medium-load-carrier'

def main():
    folder=HERE.parent; rows=table(folder); key=next(iter(rows)); r=rows[key]
    cmds=commands(Carrier("Carrier",r,10,65,10),parametric=True)
    # The model starts with no accessories installed: the first row may not offer them.
    cmds.append({'command':'parameters.change','params':{'changes':{'separators':'0','combs':'0'}}})
    for name,value in [('max_links',r['max_links']),('sep_available',r['separator']),('comb_available',int(r['type']=='E-MXA'))]:
        cmds.insert(1,{'command':'parameters.add','params':{'name':name,'expression':str(value),'unit':''}})
    features=[c['params']['name'] for c in cmds if c['command'] in ['solid.box','solid.extrude'] and c['params']['name'].startswith(('Separator ','Comb '))]
    columns=['A','B','C','W','P','sep_t','sep_w','length','separators','combs','max_links','sep_available','comb_available']
    configs=[]
    for k,row in rows.items():
        values={"param:"+n:str(row[n]) for n in ['A','B','C','W','P','sep_t','sep_w','max_links']}
        values.update({'param:length':str(10*row['P']),'param:separators':'0','param:combs':'0','param:sep_available':str(row['separator']),'param:comb_available':str(int(row['type']=='E-MXA'))})
        values.update({'suppress:'+name:True for name in features})
        configs.append((k,values))
    def rules(ids):
        out=accessory_rules(ids)
        def rule(id,condition,effect): out.append({'id':id,'name':id,'condition':condition,'effect':effect})
        rule('catalogue length',{'type':'always'},{'type':'parameter_range','parameter':'length','minimum':'10 * P','maximum':'max_links * P'})
        for parameter,available,quantities in [('separators','sep_available',sorted({0}|{q for row in rows.values() for q in range(row['min_separators'],row['max_separators']+1)})),('combs','comb_available',sorted({0}|{q for row in rows.values() for q in range(row['min_combs'],row['max_combs']+1)}))]:
            rule(parameter+' quantities',{'type':'always'},{'type':'allow_parameter_values','parameter':parameter,'expressions':[str(q) for q in quantities]})
            rule(parameter+' availability',{'type':'parameter','parameter':available,'operator':'eq','expression':'0'},{'type':'allow_parameter_values','parameter':parameter,'expressions':['0']})
        return out
    build_model(PKG,folder.name+'.sc',cmds,columns,features,configs,rules,key)

if __name__=='__main__':
    main()
