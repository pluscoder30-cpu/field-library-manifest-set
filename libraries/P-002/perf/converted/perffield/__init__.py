import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""perf surface - converted, field form, from the linux-kernel tree (ride, P-001 intake).
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Ride: perf lives in tools/perf inside the linux-6.11 tree fetched at P-001 (board-000/intake/scratch/P-001/linux-kernel/src/linux-6.11/tools/perf). One intake, counted once for linux-kernel and perf.
Boundary: the documented perf event/counting/sampling surface in field form; the perf_event_open syscall machinery and the kernel's PMU drivers are the host's and are named as the boundary (SIL-09 guest contract, not claimed converted).
Roads: SIL-07 event/ring buffers are ResidentArrays in the holographic store, read back on every lookup; SIL-04/SIL-01 sample ordering is judged by comparing field-clock readings; SIL-12 counters are WaveScalars; SIL-09 names the host I/O boundary.
"""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import PHI_INV12, FLOOR_GOVERNING, compare as _stamp_compare, elapsed as _stamp_elapsed
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract
from sil12_scalar_values import WaveScalar
PERF_TYPE_HARDWARE=0; PERF_TYPE_SOFTWARE=1; PERF_TYPE_TRACEPOINT=2; PERF_TYPE_HW_CACHE=3; PERF_TYPE_RAW=4; PERF_TYPE_BREAKPOINT=5; PERF_TYPE_MAX=6
PERF_COUNT_HW_CPU_CYCLES=0; PERF_COUNT_HW_INSTRUCTIONS=1; PERF_COUNT_HW_CACHE_REFERENCES=2; PERF_COUNT_HW_CACHE_MISSES=3; PERF_COUNT_HW_BRANCH_INSTRUCTIONS=4; PERF_COUNT_HW_BRANCH_MISSES=5; PERF_COUNT_HW_BUS_CYCLES=6; PERF_COUNT_HW_REF_CPU_CYCLES=9
PERF_COUNT_SW_CPU_CLOCK=0; PERF_COUNT_SW_TASK_CLOCK=1; PERF_COUNT_SW_PAGE_FAULTS=2; PERF_COUNT_SW_CONTEXT_SWITCHES=3; PERF_COUNT_SW_CPU_MIGRATIONS=4; PERF_COUNT_SW_PAGE_FAULTS_MAJ=6; PERF_COUNT_SW_DUMMY=9
PERF_SAMPLE_IP=1<<0; PERF_SAMPLE_TID=1<<1; PERF_SAMPLE_TIME=1<<2; PERF_SAMPLE_ADDR=1<<3; PERF_SAMPLE_READ=1<<4; PERF_SAMPLE_CALLCHAIN=1<<5; PERF_SAMPLE_ID=1<<6; PERF_SAMPLE_CPU=1<<7; PERF_SAMPLE_PERIOD=1<<8; PERF_SAMPLE_RAW=1<<10
PERF_FORMAT_TOTAL_TIME_ENABLED=1<<0; PERF_FORMAT_TOTAL_TIME_RUNNING=1<<1; PERF_FORMAT_ID=1<<2; PERF_FORMAT_GROUP=1<<3; PERF_FORMAT_LOST=1<<4
PERF_RECORD_MMAP=1; PERF_RECORD_LOST=2; PERF_RECORD_COMM=3; PERF_RECORD_EXIT=4; PERF_RECORD_FORK=7; PERF_RECORD_READ=8; PERF_RECORD_SAMPLE=9; PERF_RECORD_MMAP2=10
def host_io_contract():
    return GuestContract("perf_event_open/PMU host boundary").describe()
def _field_reading_for_time(time):
    # One unit of guest sample time is one fine step of the field
    # clock (PHI_INV12, the fine clock's own dimension, SIL-01): the
    # sample's field stamp is the field-clock reading at that step,
    # FLOOR_GOVERNING + time * PHI_INV12, with the time taken through
    # a WaveScalar. Ordering judgements compare these readings.
    return FLOOR_GOVERNING + WaveScalar(float(time)).classical * PHI_INV12
class PerfEventAttr:
    def __init__(self, type=0, config=0, sample_type=0, sample_period=0, read_format=0, disabled=False, inherit=False, wakeup_events=0):
        if not (0 <= type < PERF_TYPE_MAX): raise ValueError("type out of range")
        if config < 0: raise ValueError("config negative")
        if sample_period < 0: raise ValueError("sample_period negative")
        self.type=type; self.config=config; self.sample_type=sample_type; self.sample_period=sample_period; self.read_format=read_format; self.disabled=bool(disabled); self.inherit=bool(inherit); self.wakeup_events=wakeup_events
    def is_sampling(self): return self.sample_period>0
    def has_sample(self, bit): return bool(self.sample_type & bit)
    def to_dict(self): return {"type":self.type,"config":self.config,"sample_type":self.sample_type,"sample_period":self.sample_period,"read_format":self.read_format,"disabled":self.disabled,"inherit":self.inherit,"wakeup_events":self.wakeup_events}
class Counter:
    def __init__(self, cid, attr):
        self.id=cid; self.attr=attr; self.enabled=not attr.disabled
        self._value=WaveScalar(0); self._te=WaveScalar(0); self._tr=WaveScalar(0); self.lost=0
    @property
    def value(self): return int(self._value.classical)
    @property
    def time_enabled(self): return int(self._te.classical)
    @property
    def time_running(self): return int(self._tr.classical)
    def enable(self): self.enabled=True
    def disable(self): self.enabled=False
    def reset(self): self._value=WaveScalar(0); self._te=WaveScalar(0); self._tr=WaveScalar(0); self.lost=0
    def add(self, delta, enabled_time=0, running_time=0):
        if not self.enabled: return self.value
        self._value=WaveScalar(self.value+delta); self._te=WaveScalar(self.time_enabled+enabled_time); self._tr=WaveScalar(self.time_running+running_time); return self.value
    def scaled_value(self):
        if self.time_running==0: return 0.0
        return self.value * self.time_enabled / self.time_running
    def read(self): return {"value":self.value,"time_enabled":self.time_enabled,"time_running":self.time_running,"id":self.id,"scaled_value":self.scaled_value(),"lost":self.lost}
# One ring record in the resident store, five resident values wide:
# handle, seq, record type, guest time (WaveScalar reading), time kind
# (1 = int, 2 = float). The record's data payload is guest carriage
# by handle (see RingBuffer); no judgement is made from it.
_RING_ROW=5
_INT=1.0; _FLOAT=2.0
class RingBuffer:
    def __init__(self, capacity):
        if capacity<=0: raise ValueError("capacity")
        self.capacity=capacity; self._resident=ResidentArray([])
        self._seq=WaveScalar(0); self._lost=WaveScalar(0)
        self._next_handle=1; self._guest={}
    @property
    def lost(self): return int(self._lost.classical)
    @lost.setter
    def lost(self, v): self._lost=WaveScalar(int(v))
    def _read_rows(self):
        flat=self._resident.to_list()
        return [tuple(flat[i:i+_RING_ROW]) for i in range(0,len(flat),_RING_ROW)]
    def _sync(self, rows):
        self._resident=ResidentArray([float(v) for row in rows for v in row])
    def _record_out(self, row):
        handle=int(row[0]); t=WaveScalar(row[3]).classical
        return {"seq":int(row[1]),"type":int(row[2]),"time":int(t) if row[4]==_INT else t,"data":self._guest.get(handle)}
    def write(self, record_type, time, data=None):
        self._seq=WaveScalar(int(self._seq.classical)+1)
        rows=self._read_rows()
        if len(rows)>=self.capacity:
            self._guest.pop(int(rows[0][0]),None); rows.pop(0)
            self._lost=WaveScalar(int(self._lost.classical)+1)
        handle=self._next_handle; self._next_handle+=1
        self._guest[handle]=data
        kind=_INT if isinstance(time,int) and not isinstance(time,bool) else _FLOAT
        rows.append((float(handle), float(int(self._seq.classical)), float(record_type), WaveScalar(float(time)).classical, kind))
        self._sync(rows); return int(self._seq.classical)
    def records(self): return [self._record_out(row) for row in self._read_rows()]
    def __len__(self): return len(self._resident)//_RING_ROW
# One sample in the resident store, three resident values wide:
# handle, field-clock stamp (reading for the sample's time),
# guest time (WaveScalar reading). The sample's remaining payload
# fields (counter_id, ip, pid, value) are guest carriage by handle;
# the ordering judgement is made only on the resident stamp.
_SAMPLE_ROW=3
class Perf:
    def __init__(self):
        self.counters={}; self._cid=1; self.ring=RingBuffer(1024)
        self._sample_resident=ResidentArray([])
        self._next_handle=1; self._guest_samples={}
    def _read_sample_rows(self):
        flat=self._sample_resident.to_list()
        return [tuple(flat[i:i+_SAMPLE_ROW]) for i in range(0,len(flat),_SAMPLE_ROW)]
    def _sync_samples(self, rows):
        self._sample_resident=ResidentArray([float(v) for row in rows for v in row])
    @property
    def samples(self):
        return [dict(self._guest_samples[int(row[0])]) for row in self._read_sample_rows()]
    def sample_stamps(self):
        return [row[1] for row in self._read_sample_rows()]
    def open_counter(self, attr):
        c=Counter(self._cid, attr); self.counters[c.id]=c; self._cid+=1; return c
    def record_sample(self, counter_id, time, ip=0, pid=0, value=0):
        s={"counter_id":counter_id,"time":time,"ip":ip,"pid":pid,"value":value}
        handle=self._next_handle; self._next_handle+=1
        self._guest_samples[handle]=dict(s)
        rows=self._read_sample_rows()
        rows.append((float(handle), _field_reading_for_time(time), WaveScalar(float(time)).classical))
        self._sync_samples(rows)
        self.ring.write(PERF_RECORD_SAMPLE, time, dict(s)); return s
    def ordered_samples(self):
        def _by_field_stamp(a, b):
            # The ordering judgement compares the two samples' field
            # stamps - field-clock readings read back from the
            # resident store - through the clock road's own elapsed
            # and compare. The plain guest time is never compared.
            if round(_stamp_elapsed(a[1], b[1]), 12)==0: return 0
            return _stamp_compare(a[1], b[1])
        rows=sorted(self._read_sample_rows(), key=_cmp_to_key(_by_field_stamp))
        return [dict(self._guest_samples[int(row[0])]) for row in rows]
    def stat(self):
        out={}
        for c in self.counters.values():
            key=f"{c.attr.type}:{c.attr.config}"; r=c.read()
            if key not in out: out[key]={"value":0,"scaled_value":0.0,"count":0}
            out[key]["value"]+=r["value"]; out[key]["scaled_value"]+=r["scaled_value"]; out[key]["count"]+=1
        return out
def new_perf(): return Perf()
