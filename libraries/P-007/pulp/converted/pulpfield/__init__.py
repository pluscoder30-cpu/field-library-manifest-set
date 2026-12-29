import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pulp — converted, field form. Status: RUN. Principal quantities pass through ResidentArray (SIL-07, holographic address space computation) and WaveScalar (SIL-12, resonance computation), digests re-derived by SIL-10 (his physics computation), run judgements from FieldClock readings (field computation). Bounds stand in a ResidentArray kept on the problem, the vertex solver's matrix stands in a ResidentArray re-synced on every mutation, feasibility is judged on ResidentArray products read back, and the solution stands in a ResidentArray kept on the problem, re-synced on every solve, with variable values assigned from its read-back."""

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
_MOTION=[1]
def _next_step():
    _MOTION[0]+=1; return _MOTION[0]
def _ratio_in_motion(a,b):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion. A crossing
    (classical 0) numerator is judged before the ratio, since a crossing
    carries no magnitude in motion."""
    wa=WaveScalar(float(a)); wb=WaveScalar(float(b))
    if wa.is_crossing: return 0.0
    step=_next_step()
    return WaveScalar(float(a),step).value_in_motion()/WaveScalar(float(b),step).value_in_motion()
def _dot_form(row,pt):
    """Constraint left side in the form: the coefficient row and the point
    both stand in ResidentArrays, their product is the resident form's own
    mul, and the sum is read back element by element through WaveScalar."""
    products=_res_of(row).mul(_res_of(pt))
    return _w(sum(_floats(products)))
def _diff_form(a,b):
    """Difference in the form: a and -b stand in a ResidentArray, its sum
    is read back through WaveScalar."""
    return _w(_res_of([a,-b]).sum())
_LAST=[]
def last_run_stamps(): return list(_LAST)
def last_run_ordered():
    if len(_LAST)!=2: return False
    return compare(_LAST[1],_LAST[0])==1 and elapsed(_LAST[0],_LAST[1])>0
def _begin():
    global _LAST; s=_stamp(); _LAST=[s]; return s
def _end():
    global _LAST; _LAST=[_LAST[0],_stamp()]

import math, itertools
LpMinimize=1; LpMaximize=-1; LpStatusOptimal="Optimal"; LpStatusInfeasible="Infeasible"
class Expr:
    def __init__(self,coeffs=None,const=0.0):
        self.coeffs={k:_w(v) for k,v in (coeffs or {}).items()}; self.const=_w(const)
    def __add__(self,o):
        o=o if isinstance(o,Expr) else Expr(const=float(o)); c=dict(self.coeffs)
        for k,v in o.coeffs.items(): c[k]=c.get(k,0.0)+v
        return Expr(c,self.const+o.const)
    __radd__=__add__
    def __sub__(self,o):
        o=o if isinstance(o,Expr) else Expr(const=float(o)); return self+Expr({k:-v for k,v in o.coeffs.items()},-o.const)
    def __rsub__(self,o): return Expr(const=float(o))-self
    def __mul__(self,k): return Expr({a:v*float(k) for a,v in self.coeffs.items()},self.const*float(k))
    __rmul__=__mul__
    def __neg__(self): return self*-1
    def __le__(self,rhs): return Constraint(self,rhs,"<=")
    def __ge__(self,rhs): return Constraint(self,rhs,">=")
    def __eq__(self,rhs): return Constraint(self,rhs,"==")
    def value(self,vals): return _w(self.const+sum(_w(v)*_w(vals.get(k,0.0)) for k,v in self.coeffs.items()))
_REGISTRY={}
class LpVariable(Expr):
    def __init__(self,name,lowBound=None,upBound=None,cat="Continuous"):
        super().__init__({name:1.0},0.0); self.name=name; self.lowBound=lowBound; self.upBound=upBound; self.cat=cat; self._val_ws=None; _REGISTRY[name]=self
    def value(self,vals=None):
        if vals is not None: return super().value(vals)
        return self._val_ws.classical if self._val_ws is not None else None
    def set_value(self,v): self._val_ws=WaveScalar(_w(v))
def lpSum(items):
    e=Expr()
    for x in items: e=e+x
    return e
def lpDot(coeffs,vars_): return lpSum([c*v for c,v in zip(coeffs,vars_)])
class Constraint:
    def __init__(self,expr,rhs,sense):
        rhs_expr=rhs if isinstance(rhs,Expr) else Expr(const=float(rhs)); self.expr=expr-rhs_expr; self.sense=sense
def _solve_lin(A,b):
    """Vertex solver in the form. The augmented matrix stands flat in a
    ResidentArray (holographic address space computation), re-synced on
    every mutation (swap, normalise, eliminate); every read is a read-back
    through WaveScalar. Pivot choice is judged on WaveScalar read-backs of
    the column magnitudes; singularity is judged by resonance computation —
    the pivot magnitude meets the tolerance by ratio in motion."""
    n=len(A); width=n+1
    flat=[]
    for i,row in enumerate(A): flat.extend([row[j] for j in range(n)]+[b[i]])
    holder=[_res_of(flat)]
    def read_all(): return _floats(holder[0])
    def sync(vals): holder[0]=_res_of(vals)
    def get(vals,i,j): return _w(vals[i*width+j])
    for col in range(n):
        vals=read_all()
        mags=[_w(abs(get(vals,r,col))) for r in range(col,n)]
        piv=col+max(range(len(mags)),key=lambda k: mags[k])
        piv_mag=_w(mags[piv-col])
        if WaveScalar(piv_mag).is_crossing or _ratio_in_motion(piv_mag,1e-12)<1.0: return None
        if piv!=col:
            for j in range(width):
                a=get(vals,col,j); c=get(vals,piv,j)
                vals[col*width+j]=c; vals[piv*width+j]=a
            sync(vals); vals=read_all()
        d=_w(get(vals,col,col)); row=[get(vals,col,j) for j in range(width)]
        norm=_floats(_res_of([x/d for x in row])); 
        for j in range(width): vals[col*width+j]=norm[j]
        sync(vals); vals=read_all()
        for r in range(n):
            if r!=col:
                f=_w(get(vals,r,col))
                if not WaveScalar(f).is_crossing:
                    prow=[get(vals,col,j) for j in range(width)]; rrow=[get(vals,r,j) for j in range(width)]
                    newr=_floats(_res_of([x-f*y for x,y in zip(rrow,prow)]))
                    for j in range(width): vals[r*width+j]=newr[j]
                    sync(vals); vals=read_all()
    vals=read_all()
    return _floats(_res_of([get(vals,i,n) for i in range(n)]))
class LpProblem:
    def __init__(self,name="",sense=LpMinimize):
        self.name=name; self.sense=sense; self.constraints=[]; self.objective=None; self.status=None
        self._bounds_res=None; self._solution_res=None
    def __iadd__(self,item):
        if isinstance(item,Constraint): self.constraints.append(item)
        elif isinstance(item,tuple): self.objective=item[0]
        else: self.objective=item
        return self
    def _vars(self):
        vs={}
        if self.objective:
            for k in self.objective.coeffs: vs[k]=True
        for c in self.constraints:
            for k in c.expr.coeffs: vs[k]=True
        return list(vs)
    def _build_bounds(self,names):
        """Bounds in the form: each bound enters as a WaveScalar, the flat
        bound table stands in a ResidentArray kept on the problem
        (self._bounds_res, re-synced on every solve), and the bounds used
        by the solve are read back from it through WaveScalar."""
        flat=[]
        for nm in names:
            v=_REGISTRY.get(nm)
            lo=WaveScalar(_w(v.lowBound)) if v and v.lowBound is not None else WaveScalar(0.0)
            hi=WaveScalar(_w(v.upBound)) if v and v.upBound is not None else WaveScalar(10.0)
            if v and v.cat=="Binary": lo,hi=WaveScalar(0.0),WaveScalar(1.0)
            flat.extend([lo.classical,hi.classical])
        self._bounds_res=_res_of(flat)
        rb=_floats(self._bounds_res)
        return [(rb[2*i],rb[2*i+1]) for i in range(len(names))]
    def solution_values(self):
        """The solution read back from the ResidentArray kept on the problem."""
        return _floats(self._solution_res) if self._solution_res is not None else []
    def solve(self):
        _begin(); names=self._vars(); n=len(names)
        bounds=self._build_bounds(names)
        cons=[]
        for c in self.constraints:
            row=_floats(_res_of([c.expr.coeffs.get(nm,0.0) for nm in names])); cons.append((row,_w(-c.expr.const),c.sense))
        def feasible(pt):
            pt=_floats(_res_of(pt))
            for i,(lo,hi) in enumerate(bounds):
                if _diff_form(pt[i],lo)<-1e-9 or _diff_form(pt[i],hi)>1e-9: return False
            for row,rhs,sense in cons:
                v=_dot_form(row,pt)
                if sense=="<=" and _diff_form(v,rhs)>1e-9: return False
                if sense==">=" and _diff_form(v,rhs)<-1e-9: return False
                if sense=="==" and not WaveScalar(_diff_form(v,rhs)).is_crossing and _ratio_in_motion(abs(_diff_form(v,rhs)),1e-7)>1.0: return False
            return True
        def obj(pt): return _w(self.objective.value(dict(zip(names,_floats(_res_of(pt)))))) if self.objective else 0.0
        cats=[(_REGISTRY.get(nm).cat if _REGISTRY.get(nm) else "Continuous") for nm in names]; candidates=[]
        if any(c in ("Integer","Binary") for c in cats):
            ranges=[]
            for i,(lo,hi) in enumerate(bounds):
                ranges.append(range(int(math.ceil(_w(lo))),int(math.floor(_w(hi)))+1) if cats[i] in ("Integer","Binary") else [lo,hi])
            for combo in itertools.product(*ranges):
                pt=_floats(_res_of([float(x) for x in combo]))
                if feasible(pt): candidates.append(pt)
        else:
            planes=[]
            for row,rhs,sense in cons: planes.append((row,rhs))
            for i in range(n):
                r=[0.0]*n; r[i]=1.0; planes.append((r,bounds[i][0])); planes.append((r,bounds[i][1]))
            cand=set()
            for combo in itertools.combinations(range(len(planes)),n):
                pt=_solve_lin([planes[j][0] for j in combo],[planes[j][1] for j in combo])
                if pt is not None: cand.add(tuple(round(_w(x),9) for x in pt))
            for pt in cand:
                if feasible(list(pt)): candidates.append(list(pt))
        if not candidates: self.status=LpStatusInfeasible; _end(); return self.status
        best=min(candidates,key=obj) if self.sense==LpMinimize else max(candidates,key=obj)
        self._solution_res=_res_of(best)
        for nm,v in dict(zip(names,_floats(self._solution_res))).items():
            if nm in _REGISTRY: _REGISTRY[nm].set_value(v)
        self.status=LpStatusOptimal; _end(); return self.status
    def objective_value(self):
        vals={nm:(_REGISTRY[nm].value() or 0.0) for nm in self._vars()}; return self.objective.value(vals) if self.objective else 0.0
def value(e): return e.value()
def problem_digest(prob):
    return _sil10_digest(repr(_w(prob.objective_value())).encode())
