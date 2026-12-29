import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
casadi — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation)."""

import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil10_serialization_hash import digest as _sil10_digest
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_of(v): return ResidentArray([float(x) for x in v])
def _floats(res): return [WaveScalar(float(v)).classical for v in res.to_list()]
def _ints(res): return [int(WaveScalar(float(v)).classical) for v in res.to_list()]
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

class SX:
    def __init__(self,op,args=(),val=None,name=None):
        self.op=op; self.args=tuple(args); self.val=_w(val) if val is not None else None; self.name=name
    @staticmethod
    def sym(name): return SX("sym",name=name)
    @staticmethod
    def const(v): return SX("const",val=float(v))
    def _b(self,o,other): return SX(o,(self,other if isinstance(other,SX) else SX.const(other)))
    def __add__(self,o): return self._b("add",o)
    __radd__=__add__
    def __mul__(self,o): return self._b("mul",o)
    __rmul__=__mul__
    def __sub__(self,o): return self._b("sub",o)
    def __rsub__(self,o): return SX.const(o)._b("sub",self)
    def __neg__(self): return SX("neg",(self,))
    def __truediv__(self,o): return self._b("div",o)
    def __pow__(self,p): return SX("pow",(self,SX.const(p)))
    def eval(self,env):
        if self.op=="sym": return _w(env[self.name])
        if self.op=="const": return _w(self.val)
        a=[_w(x.eval(env)) for x in self.args]
        if self.op=="add": return _w(a[0]+a[1])
        if self.op=="mul": return _w(a[0]*a[1])
        if self.op=="sub": return _w(a[0]-a[1])
        if self.op=="div": return _w(a[0]/a[1])
        if self.op=="neg": return _w(-a[0])
        if self.op=="pow": return _w(a[0]**a[1])
        if self.op=="sin": return _w(math.sin(a[0]))
        if self.op=="cos": return _w(math.cos(a[0]))
        if self.op=="exp": return _w(math.exp(a[0]))
        if self.op=="log": return _w(math.log(a[0]))
        return _w(math.sqrt(a[0]))
    def deriv(self,var):
        if self.op=="sym": return SX.const(1.0 if self.name==var.name else 0.0)
        if self.op=="const": return SX.const(0.0)
        u=self.args[0]; du=u.deriv(var)
        if self.op=="neg": return -du
        if self.op in ("add","sub"):
            v=self.args[1]; dv=v.deriv(var); return du+dv if self.op=="add" else du-dv
        if self.op=="mul":
            v=self.args[1]; return du*v+u*v.deriv(var)
        if self.op=="div":
            v=self.args[1]; return (du*v-u*v.deriv(var))/(v**2)
        if self.op=="pow":
            p=self.args[1].val; return SX.const(p)*(u**(p-1))*du
        if self.op=="sin": return cos_(u)*du
        if self.op=="cos": return -sin_(u)*du
        if self.op=="exp": return exp_(u)*du
        if self.op=="log": return du/u
        if self.op=="sqrt": return du/(SX.const(2.0)*sqrt_(u))
        raise ValueError(self.op)
def sin_(x): return SX("sin",(x if isinstance(x,SX) else SX.const(x),))
def cos_(x): return SX("cos",(x if isinstance(x,SX) else SX.const(x),))
def exp_(x): return SX("exp",(x if isinstance(x,SX) else SX.const(x),))
def log_(x): return SX("log",(x if isinstance(x,SX) else SX.const(x),))
def sqrt_(x): return SX("sqrt",(x if isinstance(x,SX) else SX.const(x),))
sin,cos,exp,log,sqrt=sin_,cos_,exp_,log_,sqrt_
class Function:
    def __init__(self,name,inputs,outputs):
        self.name=name; self.inputs=inputs; self.outputs=outputs
    def __call__(self,**kw):
        _begin(); env={v.name:_w(kw[v.name]) for v in self.inputs}; out=[_w(o.eval(env)) for o in self.outputs]; _end(); return out
def jacobian(expr,vars_,env): return _floats(_res_of([expr.deriv(v).eval(env) for v in vars_]))
def hessian(expr,var,env): return _w(expr.deriv(var).deriv(var).eval(env))
def vertcat(*xs):
    out=[]
    for x in xs: out.extend(_floats(_res_of(x)) if isinstance(x,list) else [_w(x)])
    return _floats(_res_of(out))
def sumsqr(xs): return _w(sum(_w(x)*_w(x) for x in _floats(_res_of(xs))))
def norm2(xs): return _w(math.sqrt(sumsqr(xs)))
def matmul(A,B):
    AA=[_floats(_res_of(r)) for r in A]; BB=[_floats(_res_of(r)) for r in B]
    return [[_w(sum(AA[i][k]*BB[k][j] for k in range(len(BB)))) for j in range(len(BB[0]))] for i in range(len(AA))]
def transpose(A):
    AA=[_floats(_res_of(r)) for r in A]; return [[_w(AA[i][j]) for i in range(len(AA))] for j in range(len(AA[0]))]
def rk4_step(f,x,u,dt):
    _begin(); xv=_floats(_res_of(x)); uv=_floats(_res_of(u)); dtw=_w(dt)
    k1=_floats(_res_of(f(xv,uv))); k2=_floats(_res_of(f([a+dtw/2*b for a,b in zip(xv,k1)],uv))); k3=_floats(_res_of(f([a+dtw/2*b for a,b in zip(xv,k2)],uv))); k4=_floats(_res_of(f([a+dtw*b for a,b in zip(xv,k3)],uv)))
    out=_floats(_res_of([a+dtw/6*(b+2*c+2*d+e) for a,b,c,d,e in zip(xv,k1,k2,k3,k4)])); _end(); return out
def expr_digest(expr,env): return _sil10_digest(repr(_w(expr.eval(env))).encode())
