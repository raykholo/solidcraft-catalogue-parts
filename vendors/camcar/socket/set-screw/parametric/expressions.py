"""Export the catalogue geometry's arithmetic to Rhai without rounding coordinates."""
import inspect
import math
from types import SimpleNamespace

class Expr(str):
    def op(self, other, op): return Expr(f'({self}{op}{other})')
    def __add__(self, x): return self.op(x, '+')
    def __sub__(self, x): return self.op(x, '-')
    def __mul__(self, x): return self.op(x, '*')
    def __truediv__(self, x): return self.op(x, '/')
    def __pow__(self, x): return Expr(f'({self}).pow({float(x)})')
    def __radd__(self, x): return Expr(str(x)).op(self, '+')
    def __rsub__(self, x): return Expr(str(x)).op(self, '-')
    def __rmul__(self, x): return Expr(str(x)).op(self, '*')
    def __rtruediv__(self, x): return Expr(str(x)).op(self, '/')

def call(name, *args):
    if not any(isinstance(x, Expr) for x in args):
        return min(*args) if name=='min' else getattr(math,name)(*args)
    if name=='min': return Expr(f'min({args[0]}, {args[1]})')
    if name=='radians': return args[0]* (math.pi/180)
    return Expr(f'({args[0]}).{name}()')

def geometry(mod):
    env=dict(mod.__dict__)
    env['min']=lambda *a:call('min',*a)
    env['math']=SimpleNamespace(pi=math.pi, **{n:(lambda *a,n=n:call(n,*a)) for n in ('sqrt','tan','sin','cos','asin','radians')})
    exec(inspect.getsource(mod.geometry),env)
    return env['geometry']

def evaluate(e, values):
    class Number(float):
        def __add__(s,x):return Number(float(s)+x)
        def __sub__(s,x):return Number(float(s)-x)
        def __mul__(s,x):return Number(float(s)*x)
        def __truediv__(s,x):return Number(float(s)/x)
        def __rsub__(s,x):return Number(x-float(s))
        def __radd__(s,x):return Number(x+float(s))
        def __rmul__(s,x):return Number(x*float(s))
        def pow(s,x):return Number(float(s)**x)
    import math
    for n in ('sqrt','tan','asin','cos','sin'):setattr(Number,n,lambda s,n=n:Number(getattr(math,n)(s)))
    return float(eval(e,{'__builtins__':{}},{**{k:Number(v) for k,v in values.items()},'min':min}))
