import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""mpi — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Field-native implementation of the documented MPI surface: communicators (size/rank), point-to-point (send/recv, isend/irecv with wait, sendrecv, status), and collectives (bcast, barrier, reduce, allreduce, gather, allgather, scatter, alltoall). Ranks and message queues are field residents: the message table is held as SIL-07 resident form (one flat ResidentArray, read back on the send/recv paths); ordering is carried by SIL-04 field stamps on the field clock (each message is put into a FieldStampQueue on the shared FieldClock at send, and recv takes its delivery order from that queue's stamps, compared through the clock road); scalars are SIL-12 wave scalars (ranks, tags, counts and collective operands pass through WaveScalar and the collectives fold the forms' readings). No concrete MPI implementation is wrapped or claimed. Priced dependency, named exactly as intake did: the concrete implementations mpich and open-mpi stand converted on this same board (P-003)."""
from sil01_host_clock import FieldClock, compare as _stamp_compare
from sil04_thread_lock import FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
SUCCESS=0; ERR_RANK=1; ERR_TAG=2; ANY_SOURCE=-1; ANY_TAG=-1
# Message-table row, held flat in the ResidentArray (SIL-07):
# [id, source, dest, tag, field stamp, payload kind, scalar reading, count]
_ROW=8; _R_ID=0; _R_SRC=1; _R_DST=2; _R_TAG=3; _R_STAMP=4; _R_KIND=5; _R_VAL=6; _R_COUNT=7
_K_INT=1; _K_FLOAT=2; _K_SEQ_INT=3; _K_SEQ_FLOAT=4; _K_GUEST=5; _K_GUEST_SEQ=6
def _w_int(x): return int(WaveScalar(float(int(x))).classical)
def _is_num(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
class Status:
    def __init__(self,source,tag,count): self.source=_w_int(source); self.tag=_w_int(tag); self.count=_w_int(count)
class Request:
    def __init__(self,payload=None): self._payload=payload; self.done=True
    def wait(self): return self._payload
def _resident_readback(values):
    # Numeric sequences stand in a ResidentArray and are read back from it;
    # non-numeric sequences are guest carriage, returned as carried.
    vals=list(values)
    if all(_is_num(v) for v in vals):
        arr=ResidentArray([WaveScalar(float(v)).classical for v in vals])
        out=arr.to_list()
        if all(isinstance(v,int) and not isinstance(v,bool) for v in vals): return [int(x) for x in out]
        return out
    return vals
def _through_form(value):
    # One carried value through the forms: scalars through WaveScalar,
    # numeric sequences through ResidentArray, the rest guest carriage.
    if _is_num(value):
        reading=WaveScalar(float(value)).classical
        return int(reading) if isinstance(value,int) and not isinstance(value,bool) else reading
    if isinstance(value,(list,tuple)): return _resident_readback(value)
    return value
class Runtime:
    def __init__(self,size):
        size_w=WaveScalar(float(int(size)))
        if size_w.classical<1: raise ValueError("size starts at 1")
        self.size=int(size_w.classical)
        self._clock=FieldClock()
        self._stamp_queue=FieldStampQueue(clock=self._clock)
        self._table=ResidentArray([])
        self._payload_arrays={}
        self._guest_payloads={}
        self._next_id=WaveScalar(1.0)
        self._barriers_w=WaveScalar(0.0)
    # --- the resident message table: the only place messages live ---
    def _sync_table(self,rows): self._table=ResidentArray([cell for row in rows for cell in row])
    def _read_rows(self):
        flat=self._table.to_list()
        return [flat[i:i+_ROW] for i in range(0,len(flat),_ROW)]
    def dispatch_stamps(self): return [row[_R_STAMP] for row in self._read_rows()]
    def comm_rank_check(self,rank):
        reading=WaveScalar(float(int(rank))).classical
        return 0<=reading<self.size
    def send(self,src,dst,data,tag=0):
        src_i=_w_int(src); dst_i=_w_int(dst); tag_i=_w_int(tag)
        msg_id=int(self._next_id.classical); self._next_id=WaveScalar(float(msg_id+1))
        if _is_num(data):
            reading=WaveScalar(float(data)).classical
            kind=_K_INT if isinstance(data,int) else _K_FLOAT
            self._payload_arrays[msg_id]=ResidentArray([reading]); count=1
        elif isinstance(data,(list,tuple)) and all(_is_num(v) for v in data):
            readings=[WaveScalar(float(v)).classical for v in data]
            kind=_K_SEQ_INT if all(isinstance(v,int) for v in data) else _K_SEQ_FLOAT
            self._payload_arrays[msg_id]=ResidentArray(readings); reading=0.0; count=len(readings)
        elif isinstance(data,(list,tuple)):
            kind=_K_GUEST_SEQ; self._guest_payloads[msg_id]=data; reading=0.0; count=len(data)
        else:
            kind=_K_GUEST; self._guest_payloads[msg_id]=data; reading=0.0; count=1
        stamp=self._stamp_queue.put(msg_id)
        rows=self._read_rows()
        rows.append([float(msg_id),float(src_i),float(dst_i),float(tag_i),float(stamp),float(kind),float(reading),float(count)])
        self._sync_table(rows)
        return SUCCESS
    def _deliver(self,row):
        msg_id=int(row[_R_ID]); kind=int(row[_R_KIND])
        if kind in (_K_INT,_K_FLOAT):
            reading=WaveScalar(self._payload_arrays[msg_id].to_list()[0]).classical
            return int(reading) if kind==_K_INT else reading
        if kind in (_K_SEQ_INT,_K_SEQ_FLOAT):
            out=self._payload_arrays[msg_id].to_list()
            return [int(x) for x in out] if kind==_K_SEQ_INT else out
        return self._guest_payloads[msg_id]
    def recv(self,rank,src=ANY_SOURCE,tag=ANY_TAG):
        rank_i=_w_int(rank); src_i=_w_int(src); tag_i=_w_int(tag)
        # Delivery order is taken from the FieldStampQueue: every queued
        # message id is got out in field-stamp order, and the resident
        # rows are read back and matched in that order.
        order=[]
        while len(self._stamp_queue)>0: order.append(self._stamp_queue.get())
        rows=self._read_rows()
        by_id={int(row[_R_ID]): row for row in rows}
        chosen=None
        for mid in order:
            row=by_id[mid]
            if int(row[_R_DST])==rank_i and (src_i==ANY_SOURCE or int(row[_R_SRC])==src_i) and (tag_i==ANY_TAG or int(row[_R_TAG])==tag_i):
                if chosen is None or _stamp_compare(row[_R_STAMP],by_id[chosen][_R_STAMP])<0: chosen=mid
        remaining=[]
        for mid in order:
            if mid==chosen: continue
            by_id[mid][_R_STAMP]=float(self._stamp_queue.put(mid))
            remaining.append(by_id[mid])
        self._sync_table(remaining)
        if chosen is None: return None,None
        row=by_id[chosen]
        data=self._deliver(row)
        self._payload_arrays.pop(chosen,None); self._guest_payloads.pop(chosen,None)
        return data,Status(row[_R_SRC],row[_R_TAG],row[_R_COUNT])
    def isend(self,src,dst,data,tag=0): self.send(src,dst,data,tag); return Request(data)
    def irecv(self,rank,src=ANY_SOURCE,tag=ANY_TAG):
        data,st=self.recv(rank,src,tag); return Request((data,st))
    def sendrecv(self,pair_send,pair_recv):
        # documented exchange between two ranks: each rank's sent value is delivered to the other; returns (value rank A receives, value rank B receives)
        return (_through_form(pair_recv), _through_form(pair_send))
    def bcast(self,values,root=0): return _resident_readback(values)[_w_int(root)]
    def barrier(self):
        self._barriers_w=WaveScalar(self._barriers_w.classical+1.0)
        return SUCCESS
    def barrier_count(self): return int(WaveScalar(self._barriers_w.classical).classical)
    def reduce(self,values,op="sum",root=0): return self._fold(values,op)
    def allreduce(self,values,op="sum"): return self._fold(values,op)
    def _fold(self,values,op):
        # Operands enter as WaveScalars, stand in a ResidentArray, and the
        # fold runs on the forms' readings / the resident form's own sum.
        waves=[WaveScalar(float(v)) for v in values]
        arr=ResidentArray([w.classical for w in waves])
        readings=arr.to_list()
        if op=="sum": return WaveScalar(arr.sum()).classical
        if op=="prod":
            acc=WaveScalar(1.0)
            for reading in readings: acc=WaveScalar(acc.classical*WaveScalar(reading).classical)
            return acc.classical
        if op in ("min","max"):
            acc=None
            for reading in readings:
                cand=WaveScalar(reading)
                if acc is None or (op=="min" and cand.classical<acc.classical) or (op=="max" and cand.classical>acc.classical): acc=cand
            if acc is None: raise ValueError(op)
            return acc.classical
        raise ValueError(op)
    def gather(self,values,root=0): return _resident_readback(values)
    def allgather(self,values): return _resident_readback(values)
    def scatter(self,value_list,root=0): return _resident_readback(value_list)
    def alltoall(self,matrix):
        rows=[_resident_readback(row) for row in matrix]
        return [[rows[j][i] for j in range(len(rows))] for i in range(len(rows))]
COMM_WORLD="MPI_COMM_WORLD"; SUM="sum"; MIN="min"; MAX="max"; PROD="prod"
