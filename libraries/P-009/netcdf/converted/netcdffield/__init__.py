import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only - the conventional static stack is not a fallback in code or in words.
netcdf - converted, field form. Status: RUN. Roads: SIL-07 dominant (ResidentArray), SIL-12 secondary (WaveScalar), SIL-01 (FieldClock). Every principal quantity - dimension sizes and counts, variable shapes, sizes, sums, means, min, max, slices, attribute counts/values, total elements - passes through ResidentArray/WaveScalar forms and is read back; dataset state (dimension sizes, variable data, shapes, numeric/string attributes) is held in kept ResidentArrays between steps. Replaced shapes named in RECORD.md."""
import math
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
def _res(values):
    flat=ResidentArray([float(v) for v in values]).to_list(); return [_w(v) for v in flat]
def _ires(values):
    flat=ResidentArray([float(v) for v in values]).to_list(); return [_wi(v) for v in flat]
def _count(seq): return _wi(ResidentArray([1.0 for _ in seq]).sum())
def _sum(values): return _w(ResidentArray([float(v) for v in values]).sum())
def _prod(values):
    acc=_w(1.0)
    for v in _res(values): acc=_w(acc*v)
    return acc
def _enc(text): return ResidentArray([float(ord(c)) for c in text])
def _dec(res):
    return "".join(chr(_wi(v)) for v in res.to_list())
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0
FILL={"byte":-127.0,"int":-2147483647.0,"float":9.96921e36,"double":9.969209968386869e36}
def fill_value(dtype):
    _run_stamp()
    if dtype=="char": return _dec(_enc("\x00"))
    if dtype in ("byte","int"): return _wi(FILL[dtype])
    return _w(FILL[dtype])
class Dataset:
    """State held resident: dimension sizes in a kept ResidentArray (order in a plain name list, structural only), each variable's data and shape in kept ResidentArrays, attributes in kept ResidentArrays (numeric) / ResidentArray of code points (string). Reads are readbacks of those kept forms."""
    def __init__(self,format="NETCDF4"):
        self.format=_dec(_enc(str(format))); self._dim_names=[]; self._dim_res=ResidentArray([])
        self._var_names=[]; self._vars={}; self._attr_names=[]; self._attrs={}
    # dimensions
    def define_dimension(self,name,size):
        _run_stamp(); size=_wi(size)
        if name in self._dim_names:
            vals=self.dimension_sizes(); vals[name]=size
        else:
            self._dim_names.append(name); vals={n:self._dim_res.to_list()[i] if False else None for i,n in enumerate([])}
            old=[self.dimension_size(n) for n in self._dim_names[:-1]]; vals=None
            self._dim_res=ResidentArray(old+[float(size)]); return _wi(self._dim_res.to_list()[-1])
        # update path
        ordered=[vals[n] for n in self._dim_names]; self._dim_res=ResidentArray([float(v) for v in _ires(ordered)]); return size
    def dimension_size(self,name):
        idx=[i for i,n in enumerate(self._dim_names) if n==name][0]
        return _ires(self._dim_res.to_list())[idx]
    def dimension_sizes(self): return {n:self.dimension_size(n) for n in self._dim_names}
    def dimension_count(self): return _count(self._dim_res.to_list())
    def is_unlimited(self,name): return _wi(self.dimension_size(name))==0
    # variables
    def create_variable(self,name,dtype,dimensions,data):
        _run_stamp(); dims=tuple(dimensions)
        shape=_ires([self.dimension_size(d) for d in dims])
        size=_wi(_prod(shape)) if shape else _wi(1.0)
        flat=_res([float(v) for v in data])
        if _count(flat)!=size: raise ValueError("data length does not match shape")
        self._var_names.append(name) if name not in self._var_names else None
        self._vars[name]={"dtype":_dec(_enc(str(dtype))),"dimensions":dims,"shape_res":ResidentArray([float(v) for v in shape]),"data_res":ResidentArray(flat),"attr_names":[],"attrs":{}}
        return _ires(self._vars[name]["shape_res"].to_list())
    def variable_shape(self,name): return _ires(self._vars[name]["shape_res"].to_list())
    def variable_size(self,name): return _wi(_prod(self.variable_shape(name)))
    def variable_count(self): return _count(self._var_names)
    def variable_data(self,name): return _res(self._vars[name]["data_res"].to_list())
    def set_data(self,name,data):
        _run_stamp(); flat=_res([float(v) for v in data])
        if _count(flat)!=self.variable_size(name): raise ValueError("data length does not match shape")
        self._vars[name]["data_res"]=ResidentArray(flat); return _res(self._vars[name]["data_res"].to_list())
    def slice_variable(self,name,start,count):
        _run_stamp(); start=_wi(start); count=_wi(count); data=self.variable_data(name)
        return _res([data[i] for i in range(start,start+count)])
    def variable_sum(self,name): return _sum(self._vars[name]["data_res"].to_list())
    def variable_mean(self,name):
        data=self._vars[name]["data_res"].to_list(); return _w(_sum(data)/_count(data))
    def variable_min(self,name):
        data=_res(self._vars[name]["data_res"].to_list()); best=data[0]
        for v in data[1:]:
            if _w(v)<_w(best): best=v
        return _w(best)
    def variable_max(self,name):
        data=_res(self._vars[name]["data_res"].to_list()); best=data[0]
        for v in data[1:]:
            if _w(v)>_w(best): best=v
        return _w(best)
    # attributes: scope None = global, else variable name
    def _attr_store(self,scope):
        if scope is None: return self._attr_names,self._attrs
        v=self._vars[scope]; return v["attr_names"],v["attrs"]
    def set_attribute(self,scope,key,value):
        _run_stamp(); names,store=self._attr_store(scope)
        if isinstance(value,str): store[key]=("s",_enc(value))
        else: store[key]=("n",ResidentArray([float(value)]))
        if key not in names: names.append(key)
        return self.get_attribute(scope,key)
    def get_attribute(self,scope,key):
        names,store=self._attr_store(scope); kind,res=store[key]
        return _dec(res) if kind=="s" else _w(res.to_list()[0])
    def attribute_count(self,scope=None):
        names,store=self._attr_store(scope); return _count(names)
    def total_elements(self):
        _run_stamp(); return _wi(_sum([self.variable_size(n) for n in self._var_names])) if self._var_names else _wi(0.0)
    def format_name(self): return _dec(_enc(self.format))
def create_dataset(format="NETCDF4"):
    _run_stamp(); return Dataset(format)
def total_elements_of(ds): return ds.total_elements()
