import sys as _sys
from pathlib import Path as _Path
_ROADS=_Path(__file__).resolve().parents[5]/"board-000"/"roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0,str(_ROADS))
"""GNU Parallel documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase.
Roads: SIL-07 value arrays removed - job inputs, the job table and run results are ResidentArrays in the holographic store, read back on every use; SIL-04 thread/lock - job ordering and slot assignment are carried by FieldStampQueue/FieldLock field stamps, not host-thread timing: items are put on the queue under the lock and taken back in stamp order, and that stamp order fixes each job's rank, slot and group; SIL-03 internal pacing re-based on the field clock - every dispatch takes a FieldClock stamp on the one shared clock and successive stamps are judged by comparing the readings; SIL-12 job/slot counters are WaveScalars.
Boundary: the GNU Parallel documented command-construction and job-plan surface in field form - not the Perl program itself, not host process spawning; commands are built and planned, execution of guest commands stands as a guest contract. Item and command strings, and non-numeric run_map results, are guest carriage keyed by the handles in the resident rows; no judgement is made from that carriage.
"""
import os, shlex
from sil01_host_clock import FieldClock, compare
from sil07_value_arrays import ResidentArray
from sil04_thread_lock import FieldStampQueue, FieldLock
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock()
_Q=FieldStampQueue(clock=_CLOCK); _L=FieldLock(clock=_CLOCK)
_STAMPS=[]
_TABLE=ResidentArray([])
def dispatch_stamps(): return list(_STAMPS)
def _sync(rows):
    global _TABLE
    _TABLE=ResidentArray([float(v) for row in rows for v in row])
    return _TABLE
def _read(width):
    vals=_TABLE.to_list()
    return [vals[i:i+width] for i in range(0,len(vals),width)]
def _stamp_order(stamps):
    for prev,cur in zip(stamps,stamps[1:]):
        if compare(cur,prev)!=1: raise RuntimeError("field-clock stamps out of order")
    return stamps
def replace(template, item, slot=1, job=1):
    _STAMPS.append(_CLOCK.stamp())
    slot=int(WaveScalar(slot).classical); job=int(WaveScalar(job).classical)
    base=os.path.basename(item); stem=os.path.splitext(base)[0]; d=os.path.dirname(item) or "."
    return template.replace("{/}",base).replace("{.}",stem).replace("{//}",d).replace("{%}",str(slot)).replace("{#}",str(job)).replace("{}",item)
def expand(template, items, slots=1):
    slots=int(WaveScalar(slots).classical)
    if slots<1: raise ValueError("slots start at 1")
    items=list(items)
    with _L:
        stamps=[_Q.put(it) for it in items]
        ordered=[_Q.get() for _ in items]
    _stamp_order(stamps)
    rows=[]
    for rank,it in enumerate(ordered):
        job=int(WaveScalar(rank+1).classical); slot=int(WaveScalar((rank%slots)+1).classical)
        rows.append([float(job),float(slot),stamps[rank],float(len(str(it)))])
    _sync(rows); back=_read(4)
    return [replace(template,ordered[rank],slot=int(row[1]),job=int(row[0])) for rank,row in enumerate(back)]
def expand_cross(template, a, b):
    a=list(a); b=list(b); rows=[]
    for i,x in enumerate(a):
        for j,y in enumerate(b): rows.append([float(i),float(j)])
    _sync(rows); back=_read(2)
    return [replace(template,a[int(row[0])]+" "+b[int(row[1])]) for row in back]
def quote(s): return shlex.quote(s)
def plan_jobs(n, slots):
    slots=int(WaveScalar(slots).classical)
    if slots<1: raise ValueError("slots start at 1")
    n=int(WaveScalar(n).classical)
    with _L:
        stamps=[_Q.put(i) for i in range(n)]
        ordered=[_Q.get() for _ in range(n)]
    _stamp_order(stamps)
    rows=[]; group=0; _sync(rows)
    for rank,job in enumerate(ordered):
        in_group=sum(1 for row in _read(3) if int(row[1])==group)
        if in_group>=slots: group+=1
        rows.append([float(job),float(group),stamps[rank]]); _sync(rows)
    back=_read(3); groups={}
    for row in back: groups.setdefault(int(row[1]),[]).append(int(row[0]))
    return [groups[g] for g in sorted(groups)]
def run_map(fn, items):
    items=list(items)
    with _L:
        stamps=[_Q.put(it) for it in items]
        ordered=[_Q.get() for _ in items]
    _stamp_order(stamps)
    carriage=[]; rows=[]
    for rank,it in enumerate(ordered):
        res=fn(it); carriage.append(res)
        if isinstance(res,(int,float)) and not isinstance(res,bool):
            rows.append([float(rank),float(WaveScalar(float(res)).classical),1.0])
        else:
            rows.append([float(rank),float(len(str(res))),2.0])
    _sync(rows); back=_read(3); out=[]
    for row in back:
        handle=int(row[0]); orig=carriage[handle]
        if row[2]==1.0:
            v=WaveScalar(row[1]).classical; out.append(int(v) if isinstance(orig,int) else v)
        else:
            out.append(orig)
    return out
def joblog_entry(job, slot, command, exit_code=0):
    _STAMPS.append(_CLOCK.stamp())
    _sync([[float(WaveScalar(job).classical),float(WaveScalar(slot).classical),float(WaveScalar(exit_code).classical)]])
    row=_read(3)[0]
    return {"job":int(row[0]),"slot":int(row[1]),"command":command,"exit":int(row[2])}
def group_args(items, n):
    n=int(WaveScalar(n).classical)
    if n<1: raise ValueError("group size starts at 1")
    items=list(items)
    _sync([[float(i)] for i in range(len(items))]); back=_read(1)
    handles=[int(row[0]) for row in back]
    return [[items[h] for h in handles[i:i+n]] for i in range(0,len(handles),n)]
