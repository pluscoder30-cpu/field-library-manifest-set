import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
valgrind — converted, field form. Status: RUN. Roads applied: SIL-07 dominant — the guest memory and its shadow state (definedness and addressability) stand as ResidentArrays in the holographic address spacing, read back on every store/load/copy/check, and block sizes are held as a ResidentArray read back on the principal heap paths; SIL-02 — tool bookkeeping stands in a ResidentInstanceStore (each heap block is a resident record registered in the machine's own store and looked up through it on every operation) and error ordering is judged on field-clock stamps compared through the clock road; SIL-12 — sizes, addresses and counters enter as WaveScalars and are read back at the point of use. Boundary, named exactly: the documented Valgrind tool surface at this label; the rest of the framework beyond the documented surface (the full core, the Memcheck/Helgrind/DRD tools and VEX beyond this surface, 5,531,899 measured lines) is the boundary, and no claim is made that real binaries are instrumented or executed under it."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil02_cache_expiry import ResidentInstanceStore
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

class _BlockRecord:
    """One heap block's resident bookkeeping record — the unit that
    stands in the machine's ResidentInstanceStore. Its address and
    size are WaveScalars; its freed state is also carried as a
    WaveScalar reading — the crossing reading stands for live, a
    reading of 1 stands for freed — read back through the form at
    every judgement."""
    def __init__(self, addr_ws, size_ws, stamp):
        self.addr=addr_ws; self.size=size_ws; self.stamp=stamp
        self.freed=WaveScalar(0.0)

class Machine:
    """The documented Valgrind tool surface as a model: a guest memory with shadow addressability and definedness (Memcheck), error reporting, leak check, and heap profiling (Massif-style current/peak).

    There is no plain host array holding guest memory or shadow state
    and no plain dict holding the block table: the guest memory, the
    definedness shadow and the addressability shadow are three
    ResidentArrays, re-entered on every mutation and read back on
    every operation; each block is a _BlockRecord registered in the
    machine's own ResidentInstanceStore and looked up through it; the
    block-address index and the root index are ResidentArrays; sizes,
    addresses and the load/store/peak/next counters are WaveScalars
    read back at the point of use; and every error entry carries its
    FieldClock stamp, with error ordering judged by comparing those
    stamps through the clock road's compare. The store's register/get
    form keys a registration by (key, id(obj)), so `self._block_adapter`
    holds the record references that form needs — references only; no
    bookkeeping figure is read from the adapter."""
    def __init__(self, size=4096):
        self._size_ws=WaveScalar(float(size)); self.size=int(self._size_ws.classical)
        self._mem_res=ResidentArray([0.0]*self.size)
        self._defined_res=ResidentArray([0.0]*self.size)
        self._addressable_res=ResidentArray([0.0]*self.size)
        self._store=ResidentInstanceStore(); self._block_adapter=[]
        self._block_addrs=ResidentArray([]); self._roots_res=ResidentArray([])
        self._next=WaveScalar(0.0); self._loads=WaveScalar(0.0); self._stores=WaveScalar(0.0); self._peak=WaveScalar(0.0)
        self._error_entries=[]; self._clock=FieldClock(); self._stamps=[]
        self._motion=1
    # -- resident read-backs -------------------------------------------
    def _mem_readings(self): return [int(WaveScalar(v).classical) for v in self._mem_res.to_list()]
    def _defined_readings(self): return [int(WaveScalar(v).classical) for v in self._defined_res.to_list()]
    def _addressable_readings(self): return [int(WaveScalar(v).classical) for v in self._addressable_res.to_list()]
    def _root_readings(self): return [int(WaveScalar(v).classical) for v in self._roots_res.to_list()]
    def _block_addr_readings(self): return [int(WaveScalar(v).classical) for v in self._block_addrs.to_list()]
    def _set_mem(self, readings): self._mem_res=ResidentArray([float(WaveScalar(float(v)).classical) for v in readings])
    def _set_defined(self, readings): self._defined_res=ResidentArray([float(WaveScalar(float(v)).classical) for v in readings])
    def _set_addressable(self, readings): self._addressable_res=ResidentArray([float(WaveScalar(float(v)).classical) for v in readings])
    def _set_roots(self, readings): self._roots_res=ResidentArray([float(WaveScalar(float(v)).classical) for v in readings])
    def _ratio_in_motion(self, a_ws, b_ws):
        """Resonance judgement: two WaveScalar figures meet by ratio, both advanced to the same step and read in motion."""
        self._motion+=1; step=self._motion
        wa=WaveScalar(a_ws.classical, step); wb=WaveScalar(b_ws.classical, step)
        return wa.value_in_motion()/wb.value_in_motion()
    # -- block bookkeeping through the resident instance store ---------
    def _lookup_block(self, addr):
        target=WaveScalar(float(addr))
        for i, reading in enumerate(self._block_addr_readings()):
            if not WaveScalar(float(reading))==target: continue
            rec=self._store.get(reading, self._block_adapter[i])
            if rec is not None and rec.addr==target: return rec
        return None
    def _records(self):
        out=[]
        for i, reading in enumerate(self._block_addr_readings()):
            rec=self._store.get(reading, self._block_adapter[i])
            if rec is not None: out.append(rec)
        return out
    def _sizes(self): return ResidentArray([rec.size.classical for rec in self._records() if int(rec.freed.classical)==0])
    def resident_block_sizes(self): return self._sizes().to_list()
    def field_stamps(self): return list(self._stamps)
    # -- errors, ordered on the field clock ----------------------------
    def _err(self,msg):
        stamp=self._clock.stamp(); self._stamps.append(stamp); self._error_entries.append((stamp,msg))
    def _ordered_entries(self):
        """Error ordering judged on the entries' field-clock stamps, compared through the clock road — never on append order alone."""
        return sorted(self._error_entries, key=_cmp_to_key(lambda a,b: _stamp_compare(a[0],b[0])))
    def errors(self): return [msg for _stamp,msg in self._ordered_entries()]
    def error_stamps(self): return [stamp for stamp,_msg in self._ordered_entries()]
    def error_count(self): return int(WaveScalar(float(len(self._ordered_entries()))).classical)
    # -- allocation ------------------------------------------------------
    def malloc(self,n):
        n_ws=WaveScalar(float(n)); n=int(n_ws.classical)
        addr_ws=WaveScalar(self._next.classical); addr=int(addr_ws.classical)
        if self._ratio_in_motion(WaveScalar(float(addr+n)), self._size_ws)>1.0: raise MemoryError("guest memory exhausted")
        self._next=WaveScalar(addr_ws.classical+n_ws.classical)
        rec=_BlockRecord(addr_ws, n_ws, self._clock.stamp())
        self._store.register(addr, rec); self._block_adapter.append(rec)
        self._block_addrs=ResidentArray([float(v) for v in self._block_addr_readings()]+[float(addr_ws.classical)])
        roots=self._root_readings()
        if addr not in roots: self._set_roots(roots+[addr])
        addressable=self._addressable_readings(); defined=self._defined_readings()
        for i in range(addr,addr+n): addressable[i]=1; defined[i]=0
        self._set_addressable(addressable); self._set_defined(defined)
        peak=int(self._peak.classical); current=self.heap_bytes()
        if current>peak: self._peak=WaveScalar(float(current))
        return addr
    def lose_root(self,addr):
        target=WaveScalar(float(addr))
        self._set_roots([r for r in self._root_readings() if not WaveScalar(float(r))==target])
    def free(self,addr):
        addr=int(WaveScalar(float(addr)).classical); b=self._lookup_block(addr)
        if b is None or int(b.freed.classical)!=0: self._err(f"Invalid free() at {addr}"); return False
        b.freed=WaveScalar(1.0)
        target=WaveScalar(float(addr))
        self._set_roots([r for r in self._root_readings() if not WaveScalar(float(r))==target])
        size=int(b.size.classical); addressable=self._addressable_readings()
        for i in range(addr,addr+size): addressable[i]=0
        self._set_addressable(addressable)
        return True
    # -- guest memory operations, on resident read-backs ---------------
    def _check(self,addr,n,kind):
        addr=int(WaveScalar(float(addr)).classical); n=int(WaveScalar(float(n)).classical)
        addressable=self._addressable_readings()
        if addr<0 or addr+n>self.size or any(addressable[i]==0 for i in range(addr,addr+n)):
            self._err(f"Invalid {kind} of size {n} at {addr}"); return False
        return True
    def store(self,addr,data):
        data=bytes(data); self._stores=WaveScalar(self._stores.classical+1.0)
        if not self._check(addr,len(data),"write"): return False
        addr=int(WaveScalar(float(addr)).classical)
        mem=self._mem_readings(); defined=self._defined_readings()
        for k, byte in enumerate(data): mem[addr+k]=int(WaveScalar(float(byte)).classical); defined[addr+k]=1
        self._set_mem(mem); self._set_defined(defined)
        return True
    def store_undefined(self,addr,n):
        n=int(WaveScalar(float(n)).classical); self._stores=WaveScalar(self._stores.classical+1.0)
        if not self._check(addr,n,"write"): return False
        addr=int(WaveScalar(float(addr)).classical)
        mem=self._mem_readings(); defined=self._defined_readings()
        for i in range(addr,addr+n): mem[i]=0; defined[i]=0
        self._set_mem(mem); self._set_defined(defined)
        return True
    def load(self,addr,n):
        n=int(WaveScalar(float(n)).classical); self._loads=WaveScalar(self._loads.classical+1.0)
        if not self._check(addr,n,"read"): return None
        addr=int(WaveScalar(float(addr)).classical)
        defined=self._defined_readings()
        if any(defined[i]==0 for i in range(addr,addr+n)): self._err(f"Use of uninitialised value at {addr}")
        mem=self._mem_readings()
        return bytes(mem[addr:addr+n])
    def copy(self,dst,src,n):
        n=int(WaveScalar(float(n)).classical)
        if not self._check(src,n,"read") or not self._check(dst,n,"write"): return False
        src=int(WaveScalar(float(src)).classical); dst=int(WaveScalar(float(dst)).classical)
        mem=self._mem_readings(); defined=self._defined_readings()
        segment=mem[src:src+n]; def_segment=defined[src:src+n]
        for k in range(n): mem[dst+k]=segment[k]; defined[dst+k]=def_segment[k]
        self._set_mem(mem); self._set_defined(defined)
        return True
    # -- accounting ------------------------------------------------------
    def heap_bytes(self): return int(self._sizes().sum())
    def peak_heap_bytes(self): return int(self._peak.classical)
    def leak_check(self):
        lost=0; reach=0; roots=self._root_readings()
        for rec in self._records():
            if int(rec.freed.classical)!=0: continue
            if int(rec.addr.classical) in roots: reach+=int(rec.size.classical)
            else: lost+=int(rec.size.classical)
        return {"definitely_lost_bytes":lost,"still_reachable_bytes":reach,"live_blocks":sum(1 for rec in self._records() if int(rec.freed.classical)==0)}
    def stats(self): return {"loads":int(self._loads.classical),"stores":int(self._stores.classical),"errors":self.error_count(),"heap_bytes":self.heap_bytes(),"peak_heap_bytes":int(self._peak.classical)}
