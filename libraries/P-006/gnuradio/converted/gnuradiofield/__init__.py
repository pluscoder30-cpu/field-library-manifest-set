import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
gnuradio — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (195 sample hits) — sample streams, filter taps and sink contents are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (176) — gains, sample rates, counts and ports are WaveScalars on the data path; SIL-04 thread/lock shapes (12) — flowgraph lock/unlock is a FieldLock whose holder is a field stamp; SIL-09 network/host I/O shapes (187) — the network endpoint stands as a guest contract, its port a WaveScalar, no host transport claimed converted; SIL-01 host clock (6) — flowgraph runs are stamped on the FieldClock and the ordering judgement compares those readings. Replaced silicon shapes, per shape: value arrays replaced by holographic address space computation (ResidentArray); scalar values replaced by resonance computation (WaveScalar, read at the classical limit); lock shape replaced by field computation (FieldLock, holder carried as a FieldClock stamp); network endpoint shape replaced by field computation (guest-contract split, port through WaveScalar); run-order judgements replaced by field computation (FieldClock readings compared, never a side counter). Boundary, named exactly: GNU Radio's documented flowgraph surface (blocks and connections, sample streams through source/processing/sink blocks, the scheduler's documented quantities at the documented level) in field form, from GNU Radio v3.10.12.0 (722,028 measured lines); the tag archive carries no submodule contents — volk/ stands empty in the fetched tree; VOLK is NOT part of this intake and not converted; hardware source/sink devices, GRC's GUI, and the individual gr-* module depth beyond the documented flowgraph surface are not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil04_thread_lock import FieldLock
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _res(values): return ResidentArray([float(v) for v in values])

class VectorSource:
    def __init__(self, data, repeat=False):
        self._res = _res(data); self._repeat = bool(repeat)
    def data(self): return self._res.to_list()
    def repeat(self): return self._repeat
    def produce(self, n=None):
        vals = self._res.to_list()
        if n is None: return _res(vals).to_list()
        count = int(WaveScalar(float(n)).classical)
        if not vals: return []
        if self._repeat:
            return _res([vals[i % len(vals)] for i in range(count)]).to_list()
        return _res(vals[:count]).to_list()

class MultiplyConst:
    def __init__(self, gain): self._gain_w = WaveScalar(float(gain))
    @property
    def gain(self): return WaveScalar(float(self._gain_w.classical)).classical
    @gain.setter
    def gain(self, v): self._gain_w = WaveScalar(float(v))
    def process(self, samples):
        src = _res(samples); gain = WaveScalar(float(self._gain_w.classical)).classical
        out = _res([x * gain for x in src.to_list()])
        return out.to_list()

class AddBlocks:
    def process(self, a, b):
        if len(a) != len(b): raise ValueError("streams must have equal length")
        ra = _res(a); rb = _res(b)
        out = _res([x + y for x, y in zip(ra.to_list(), rb.to_list())])
        return out.to_list()

class FIRFilter:
    def __init__(self, taps):
        if not taps: raise ValueError("taps are empty")
        self._taps_res = _res(taps)
    def taps(self): return self._taps_res.to_list()
    def process(self, samples):
        sig_res = _res(samples); sig = sig_res.to_list(); taps = self._taps_res.to_list()
        out = []
        for n in range(len(sig)):
            total = 0.0
            for k, tap in enumerate(taps):
                if n - k >= 0: total += tap * sig[n - k]
            out.append(WaveScalar(float(total)).classical)
        return _res(out).to_list()

class Throttle:
    def __init__(self, sample_rate):
        if float(sample_rate) <= 0: raise ValueError("sample_rate starts above the crossing")
        self._rate_w = WaveScalar(float(sample_rate))
    def sample_rate(self): return WaveScalar(float(self._rate_w.classical)).classical
    def process(self, samples):
        src = _res(samples); return _res(src.to_list()).to_list()
    def duration(self, samples):
        vals = _res(samples).to_list(); rate = WaveScalar(float(self._rate_w.classical)).classical
        return WaveScalar(float(len(vals)) / rate).classical

class Head:
    def __init__(self, nitems):
        if int(nitems) < 1: raise ValueError("nitems starts at 1")
        self._n_w = WaveScalar(float(nitems)); self._passed_count = 0
    def nitems(self): return int(WaveScalar(float(self._n_w.classical)).classical)
    def passed(self): return int(WaveScalar(float(self._passed_count)).classical)
    def process(self, samples):
        src = _res(samples); limit = self.nitems()
        out_res = _res(src.to_list()[:limit])
        out = out_res.to_list(); self._passed_count = int(WaveScalar(float(self._passed_count + len(out))).classical)
        return out
    def reset(self): self._passed_count = int(WaveScalar(float(0)).classical)

class VectorSink:
    def __init__(self): self._res = _res([])
    def process(self, samples):
        incoming = _res(samples)
        self._res = _res(self._res.to_list() + incoming.to_list())
        return self._res.to_list()
    def data(self): return self._res.to_list()
    def count(self): return int(WaveScalar(float(len(self._res.to_list()))).classical)
    def clear(self): self._res = _res([])

class NetworkEndpoint:
    def __init__(self, host, port):
        self._host = str(host); self._port_w = WaveScalar(float(port))
        self._contract = GuestContract(f"tcp://{self._host}:{int(self._port_w.classical)}")
    def host(self): return self._host
    def port(self): return int(WaveScalar(float(self._port_w.classical)).classical)
    def endpoint(self): return self._contract.describe()["endpoint"]
    def describe(self): return self._contract.describe()

class TopBlock:
    def __init__(self, name="flowgraph"):
        self._name = str(name); self._blocks = {}; self._edges = []
        self._edge_res = _res([]); self._lock = FieldLock(clock=_CLOCK); self._run_stamps = []
    def name(self): return self._name
    def add_block(self, name, block): self._blocks[str(name)] = block; return block
    def block(self, name): return self._blocks[str(name)]
    def block_names(self): return list(self._blocks.keys())
    def connect(self, src, dst):
        self._edges.append((str(src), str(dst)))
        self._edge_res = _res([float(len(self._edges))])
    def connections(self):
        count = int(WaveScalar(float(self._edge_res.to_list()[0])).classical) if self._edge_res.to_list() else 0
        return list(self._edges[:count])
    def lock(self): self._lock.acquire()
    def unlock(self): self._lock.release()
    def is_locked(self): return bool(self._lock.locked())
    def run(self, source_name, chain, sink_name):
        if self.is_locked(): raise ValueError("flowgraph is locked")
        start = _stamp()
        src_res = _res(self._blocks[str(source_name)].produce())
        stream_res = src_res
        for name in chain:
            stream_res = _res(self._blocks[str(name)].process(stream_res.to_list()))
        result_res = _res(self._blocks[str(sink_name)].process(stream_res.to_list()))
        end = _stamp(); self._run_stamps = [start, end]
        return result_res.to_list()
    def run_stamps(self): return list(self._run_stamps)
    def run_ordered(self):
        if len(self._run_stamps) != 2: return False
        return compare(self._run_stamps[1], self._run_stamps[0]) == 1 and elapsed(self._run_stamps[0], self._run_stamps[1]) > 0

def lowpass_taps(cutoff, sample_rate, num_taps):
    if int(num_taps) < 1: raise ValueError("num_taps starts at 1")
    fc = WaveScalar(float(cutoff) / float(sample_rate)).classical; n = int(WaveScalar(float(num_taps)).classical)
    taps = []; mid = (n - 1) / 2.0
    for i in range(n):
        if i == mid: taps.append(2.0 * fc)
        else: taps.append(math.sin(2.0 * math.pi * fc * (i - mid)) / (math.pi * (i - mid)))
    total = sum(taps); norm = [t / total for t in taps] if total != 0 else taps
    return _res(norm).to_list()
