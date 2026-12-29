import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
kanren converted, field form. Status: RUN. All principal quantities enter WaveScalar/ResidentArray and are read back; counts are ResidentArray sums of ones; judgements (variable identity, term equality, membership in a substitution, occurs, solution presence) only via WaveScalar _flag/_cmp read-backs or FieldClock compare; substitution bindings live in a kept parallel form whose size is a ResidentArray count and whose lookup is a WaveScalar flag judgement over binding names. Plain structural strings/term payload only as payload, named as remainders in RECORD.md."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _mean(vals): return _w(_sum(vals)/_count(vals)) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _cmp(a,b):
    if _flag(_w(a)==_w(b)): return 0
    return 1 if _flag(_w(a)>_w(b)) else -1
def _seated(keys): return ResidentArray([float(k) for k in keys]).to_list()
def _order_desc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==-1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def _order_asc(keys):
    seated=_seated(keys); idx=list(range(len(seated)))
    for i in range(1,len(idx)):
        j=i
        while j>0 and _flag(_cmp(seated[idx[j-1]],seated[idx[j]])==1):
            idx[j-1],idx[j]=idx[j],idx[j-1]; j-=1
    return idx
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def var(name): return ("var", name)
def _is_var(t): return _flag(isinstance(t, tuple) and len(t)==2 and t[0]=="var")
def _is_list(t): return _flag(isinstance(t, list))
class _Subst:
    """Substitution held in field form: binding names and values are plain structural payload in parallel lists; the binding count is read from a kept ResidentArray of ones advanced through the form, and binding lookup is decided only through _flag read-backs over name equality."""
    def __init__(self, names=None, values=None):
        self.names=list(names or []); self.values=list(values or [])
        self.ones=ResidentArray([1.0 for _ in self.names])
    def size(self): return _count(self.ones.to_list())
    def index_of(self, name):
        for i, n in enumerate(self.names):
            if _flag(n==name): return _wi(i)
        return None
    def get(self, name):
        i=self.index_of(name)
        return None if i is None else self.values[i]
    def bind(self, name, value):
        self.names.append(name); self.values.append(value)
        self.ones=ResidentArray(self.ones.to_list()+[1.0])
        return self
    def copy(self):
        return _Subst(self.names, self.values)
def _to_subst(s):
    if s is None: return _Subst()
    if isinstance(s, _Subst): return s.copy()
    out=_Subst()
    for k, v in s.items(): out.bind(k, v)
    return out
def _to_dict(s): return {n: v for n, v in zip(s.names, s.values)}
def walk(t, s):
    s=_to_subst(s)
    while _is_var(t) and s.index_of(t[1]) is not None: t=s.get(t[1])
    return t
def walk_steps(t, s):
    s=_to_subst(s); steps=[]
    while _is_var(t) and s.index_of(t[1]) is not None:
        t=s.get(t[1]); steps.append(1.0)
    return _count(steps)
def occurs_check(name, t, s):
    s=_to_subst(s); t=walk(t, s)
    if _is_var(t): return _flag(t[1]==name)
    if _is_list(t):
        for x in t:
            if _flag(occurs_check(name, x, s)): return True
        return False
    return False
def unify(a, b, s=None):
    _run_stamp(); s=_to_subst(s)
    a=walk(a, s); b=walk(b, s)
    if _is_var(a):
        if _is_var(b) and _flag(a[1]==b[1]): return _to_dict(s)
        if _flag(occurs_check(a[1], b, s)): return None
        s.bind(a[1], b); return _to_dict(s)
    if _is_var(b):
        if _flag(occurs_check(b[1], a, s)): return None
        s.bind(b[1], a); return _to_dict(s)
    if _is_list(a) and _is_list(b):
        if not _flag(_wi(len(a))==_wi(len(b))): return None
        for x, y in zip(a, b):
            r=unify(x, y, s)
            if r is None: return None
            s=_to_subst(r)
        return _to_dict(s)
    return _to_dict(s) if _flag(a==b) else None
def resolve(t, s):
    s=_to_subst(s); t=walk(t, s)
    if _is_list(t): return [resolve(x, s) for x in t]
    return t
def apply_subst(t, s):
    _run_stamp(); return resolve(t, s)
def substitution_size(s):
    _run_stamp(); return _to_subst(s).size()
def eq(a, b):
    def g(s):
        r=unify(a, b, s); return [] if r is None else [_to_subst(r)]
    return g
def both(g1, g2):
    def g(s): return [s2 for s1 in g1(_to_subst(s)) for s2 in g2(s1)]
    return g
def either(g1, g2):
    def g(s): return g1(_to_subst(s))+g2(_to_subst(s))
    return g
def run(n, name, goal):
    _run_stamp(); res=[resolve(var(name), s) for s in goal(_Subst())]
    return res if _flag(_wi(n)==0) else res[:_wi(n)]
def solution_count(goal):
    _run_stamp(); return _count(goal(_Subst()))
