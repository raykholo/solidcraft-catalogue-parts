"""Evaluate a profile numerically while retaining native parameter expressions."""
import math
class Expression:
    def __init__(self,text,value):self.text,self.value=text,float(value)
    def __float__(self):return self.value
    def __format__(self,fmt):return format(self.value,fmt)
    def __bool__(self):return bool(self.value)
    def __repr__(self):return self.text
    def op(self,other,operator,fn):
        b=other if isinstance(other,Expression) else Expression(str(other),other)
        return Expression(f'({self.text}{operator}{b.text})',fn(self.value,b.value))
    def __add__(self,b):return self.op(b,'+',lambda x,y:x+y)
    def __radd__(self,b):return self+b
    def __sub__(self,b):return self.op(b,'-',lambda x,y:x-y)
    def __rsub__(self,b):return Expression(str(b),b)-self
    def __mul__(self,b):return self.op(b,'*',lambda x,y:x*y)
    def __rmul__(self,b):return self*b
    def __truediv__(self,b):return self.op(b,'/',lambda x,y:x/y)
    def __rtruediv__(self,b):return Expression(str(b),b)/self
    def __neg__(self):return Expression('-'+self.text,-self.value)
    def __abs__(self):return Expression('abs('+self.text+')',abs(self.value))
    def __lt__(self,b):return self.value<float(b)
    def __le__(self,b):return self.value<=float(b)
    def __gt__(self,b):return self.value>float(b)
    def __ge__(self,b):return self.value>=float(b)
    def __eq__(self,b):return self.value==float(b) if isinstance(b,(Expression,int,float)) else False
class Functions:
    pi=math.pi
    @staticmethod
    def radians(x):return Expression(x.text if isinstance(x,Expression) else str(x),math.radians(float(x)))
    def __getattr__(self,name):
        def fn(*args):
            value=getattr(math,name)(*[float(a) for a in args])
            if any(isinstance(a,Expression) for a in args):
                # Native trig functions use degrees; Python evaluates radians.
                if name in ('atan2','asin','acos','atan'): value_text=name+'('+','.join(a.text if isinstance(a,Expression) else str(a) for a in args)+')'
                else:value_text=name+'('+','.join(a.text if isinstance(a,Expression) else str(a) for a in args)+')'
                return Expression(value_text,value)
            return value
        return fn

def encode(value):
    if isinstance(value,Expression):return value.text
    if isinstance(value,dict):return {k:encode(v) for k,v in value.items()}
    if isinstance(value,list):return [encode(v) for v in value]
    if isinstance(value,tuple):return [encode(v) for v in value]
    return value
