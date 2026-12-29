import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only - the conventional static stack is not a fallback in code or in words.
schema-validation - converted, field form, CONCEPT-BUILT. Status: RUN. There was no upstream source. Roads: SIL-07 dominant (ResidentArray), SIL-12 secondary (WaveScalar), SIL-01 (FieldClock). Every principal quantity - error counts, missing counts, string/array lengths, numeric range values, schema depth, validation counts, validity judgements - passes through ResidentArray/WaveScalar forms and is read back; a Validator holds its last error count and validation count in kept ResidentArrays between steps. Replaced shapes named in RECORD.md."""
import re
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(round(WaveScalar(float(x)).classical))
def _count(seq): return _wi(ResidentArray([1.0 for _ in seq]).sum())
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def _lt(a,b): return _flag(_w(a)<_w(b))
def _gt(a,b): return _flag(_w(a)>_w(b))
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0
def type_name(v):
    _run_stamp()
    if isinstance(v,bool): return "boolean"
    if isinstance(v,int): return "integer"
    if isinstance(v,float): return "number"
    if isinstance(v,str): return "string"
    if isinstance(v,list): return "array"
    if isinstance(v,dict): return "object"
    if v is None: return "null"
    return "unknown"
def _type_ok(v,t):
    if t=="any": return _flag(True)
    if t=="number": return _flag(type_name(v) in ("integer","number"))
    return _flag(type_name(v)==t)
def _errors(v,s,path):
    errs=[]
    if not isinstance(s,dict): return errs
    t=s.get("type")
    if t is not None and not _type_ok(v,t):
        errs.append(f"{path}: expected {t}"); return errs
    if "enum" in s and not _flag(v in s["enum"]): errs.append(f"{path}: not in enum")
    if isinstance(v,(int,float)) and not isinstance(v,bool):
        if "minimum" in s and _lt(v,s["minimum"]): errs.append(f"{path}: below minimum {s['minimum']}")
        if "maximum" in s and _gt(v,s["maximum"]): errs.append(f"{path}: above maximum {s['maximum']}")
    if isinstance(v,(str,list)):
        n=_count(v)
        if "min_length" in s and _lt(n,s["min_length"]): errs.append(f"{path}: shorter than min_length {s['min_length']}")
        if "max_length" in s and _gt(n,s["max_length"]): errs.append(f"{path}: longer than max_length {s['max_length']}")
        if "min_items" in s and _lt(n,s["min_items"]): errs.append(f"{path}: shorter than min_length {s['min_items']}")
        if "max_items" in s and _gt(n,s["max_items"]): errs.append(f"{path}: longer than max_length {s['max_items']}")
    if isinstance(v,str) and "pattern" in s and not _flag(re.search(s["pattern"],v) is not None): errs.append(f"{path}: does not match pattern {s['pattern']}")
    if isinstance(v,list) and "items" in s:
        for i,item in enumerate(v): errs.extend(_errors(item,s["items"],f"{path}[{i}]"))
    if isinstance(v,dict):
        for name in s.get("required",[]):
            if not _flag(name in v): errs.append(f"{path}: missing required field '{name}'")
        for name,sub in s.get("properties",{}).items():
            if _flag(name in v): errs.extend(_errors(v[name],sub,f"{path}.{name}"))
    return errs
def validate_value(v,s,path="$"):
    _run_stamp(); e=_errors(v,s,path); c=_count(e); return {"valid": _flag(c==0), "errors": e, "error_count": c}
def validate(data,schema): return validate_value(data,schema)
def is_valid(data,schema): return validate(data,schema)["valid"]
def check_required(data,required):
    _run_stamp(); m=[n for n in required if not _flag(n in data)]; return {"missing": m, "missing_count": _count(m)}
def range_check(v,minimum=None,maximum=None):
    _run_stamp()
    if minimum is not None and _lt(v,minimum): return _flag(False)
    if maximum is not None and _gt(v,maximum): return _flag(False)
    return _flag(True)
def pattern_match(v,pattern):
    _run_stamp(); return _flag(re.search(pattern,v) is not None)
def length_check(v,min_length=None,max_length=None):
    _run_stamp(); n=_count(v)
    if min_length is not None and _lt(n,min_length): return _flag(False)
    if max_length is not None and _gt(n,max_length): return _flag(False)
    return _flag(True)
def count_errors(errors):
    _run_stamp(); return _count(errors)
def schema_depth(s):
    _run_stamp()
    if not isinstance(s,dict): return _wi(0.0)
    depths=[schema_depth(sub) for sub in s.get("properties",{}).values()]
    if "items" in s: depths.append(schema_depth(s["items"]))
    best=_wi(0.0)
    for d in depths:
        if _gt(d,best): best=_wi(d)
    return _wi(best+1)
class Validator:
    """Last error count and validation count held in kept ResidentArrays between validations."""
    def __init__(self,schema):
        self.schema=schema; self._last_res=ResidentArray([0.0]); self._count_res=ResidentArray([])
    def validate(self,data):
        r=validate(data,self.schema)
        self._last_res=ResidentArray([float(r["error_count"])])
        self._count_res=ResidentArray([1.0 for _ in range(self.validation_count())]+[1.0])
        return {"valid": r["valid"], "errors": list(r["errors"]), "error_count": _wi(self._last_res.to_list()[0])}
    def last_error_count(self): return _wi(self._last_res.to_list()[0])
    def validation_count(self): return _count(self._count_res.to_list())
