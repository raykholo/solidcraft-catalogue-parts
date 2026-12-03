import sys,os,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
(ROOT/'.lane').mkdir(exist_ok=True)
os.environ['TMPDIR']=str(ROOT/'.lane')
from runtime.parametric import kit as pk

def part_from_result(R,res,code):
    row=dict(R.tables['sizes'][res['configuration']]);row['family']=str(row['family']).zfill(2)
    return R.gen.module('sprocket').Sprocket(code,{k:str(v) for k,v in row.items()})
GEN=pk.Gen(gid='misumi.sprocket.sprocket',sample='C-SPA25B17-S-9',pkg=HERE/'sprocket',model='sprocket.sc',part_from_result=part_from_result)
class Runner(pk.Runner):
    def spec_check(self,part,host_sc,out,body):
        # The inserted component keeps the ordering code; only its body name differs.
        # Preserve metadata queries while adapting model.faces to that body.
        chk=self.gen.module('check'); original=chk.run_measure
        def measured(sc,cmds,directory,name):
            adapted=copy.deepcopy(cmds)
            for command in adapted:
                if command['command']=='model.faces':command['params']['body']=body
            return original(sc,adapted,directory,name)
        chk.run_measure=measured
        try:
            rows=chk.check(part,str(host_sc),str(out)).rows
        finally:chk.run_measure=original
        return {'rows':len(rows),'failed':[f'{r[1]}: spec {r[2]} got {r[3]}' for r in rows if not r[0]]}
    def python_message(self,code):
        try:self.gen.module('sprocket').parse(code);return 'accepted'
        except ValueError as ex:return str(ex)
pk.Runner=Runner
if __name__=='__main__':pk.main(GEN)
