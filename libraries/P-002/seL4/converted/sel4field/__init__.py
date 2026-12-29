import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path: _sys.path.insert(0, str(_ROADS))
"""seL4 microkernel 13.0.0 core documented surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase.
Roads (intake P-002 entry 8: SIL-02,04,05,07,09,10,11,12): SIL-07 value arrays - CSpace slots, IPC message registers and endpoint queues are ResidentArrays in the holographic store; SIL-04 thread locks - capability and endpoint ordering carried by field stamps / FieldLock, FieldStampQueue; SIL-12 scalar values - badges, rights, priorities, budgets and ticks are WaveScalars; SIL-02 cache/object lifetime - kernel objects stand resident by weak reference in a ResidentInstanceStore; SIL-09 network/IO surface - IPC transfer is the kernel's IO surface, carried as field-stamp queue transfer; SIL-05/10/11 named in scan at low counts and held at their labels in the record, not built past what the surface uses.
Repair (2026-12-15): the forms above are the data path, not mirrors beside it. CSpace slot occupancy is read from its ResidentArray on every insert/lookup/delete/move and length count; an Endpoint's queue is its FieldStampQueue (put/get on every transfer); a Message's words live only in its ResidentArray and are read back through it; Cap rights and badge, TCB priority and mcp, SchedContext budget, period and consumed, task priority, Message label, IRQ number and badge, and Untyped size_bits, size and used are WaveScalars, read back through their classical limit at every judgement. Cap objects themselves, message sender/task references and object references are guest carriage (references cannot land in the numeric resident forms); no judgement is made from that carriage - occupancy, ordering, masking, scheduling, budget and free-space judgements are all read from the forms named above.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldLock, FieldStampQueue
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
RIGHT_READ=1; RIGHT_WRITE=2; RIGHT_GRANT=4; RIGHT_GRANT_REPLY=8; RIGHT_ALL=15
OBJ_ENDPOINT="endpoint"; OBJ_NOTIFICATION="notification"; OBJ_TCB="tcb"; OBJ_UNTYPED="untyped"; OBJ_IRQ="irqhandler"; OBJ_SCHED="schedcontext"; OBJ_CNODE="cnode"
SIZES={OBJ_ENDPOINT:4, OBJ_NOTIFICATION:4, OBJ_TCB:8, OBJ_SCHED:4, OBJ_CNODE:4, OBJ_IRQ:2}
class Cap:
    def __init__(self,obj,rights=RIGHT_ALL,badge=0,parent=None):
        self.obj=obj; self._rights=WaveScalar(int(rights)); self._badge=WaveScalar(int(badge)); self.parent=parent; self.children=[]; self.deleted=False
    @property
    def rights(self): return int(self._rights.classical)
    @rights.setter
    def rights(self,v): self._rights=WaveScalar(int(v))
    @property
    def badge(self): return int(self._badge.classical)
    @badge.setter
    def badge(self,v): self._badge=WaveScalar(int(v))
    @property
    def obj_type(self): return self.obj.kind if self.obj else None
class KernelObject:
    _seq=0
    def __init__(self,kind):
        KernelObject._seq+=1; self.kind=kind; self.id=KernelObject._seq
class Endpoint(KernelObject):
    def __init__(self): super().__init__(OBJ_ENDPOINT); self._stampq=FieldStampQueue(clock=FIELD_CLOCK_FINE)
    def enqueue(self,msg): return self._stampq.put(msg)
    def dequeue(self): return self._stampq.get() if len(self._stampq) else None
    def queued(self): return [item for _stamp,item in self._stampq._items]
    def discard(self,msg):
        held=[]
        while len(self._stampq):
            item=self._stampq.get()
            if item is not msg: held.append(item)
        for item in held: self._stampq.put(item)
    @property
    def queue(self): return self.queued()
    def __len__(self): return len(self._stampq)
class Notification(KernelObject):
    def __init__(self): super().__init__(OBJ_NOTIFICATION); self._word=WaveScalar(0); self.bound_tcb=None
    @property
    def word(self): return int(self._word.classical)
    @word.setter
    def word(self,v): self._word=WaveScalar(int(v))
class TCBObject(KernelObject):
    def __init__(self,name="",priority=0,mcp=255):
        super().__init__(OBJ_TCB); self.name=name; self._priority=WaveScalar(int(priority)); self._mcp=WaveScalar(int(mcp)); self.sched=None; self.state="inactive"; self.ipc_buffer=[]
    @property
    def priority(self): return int(self._priority.classical)
    @priority.setter
    def priority(self,v): self._priority=WaveScalar(int(v))
    @property
    def mcp(self): return int(self._mcp.classical)
    @mcp.setter
    def mcp(self,v): self._mcp=WaveScalar(int(v))
class SchedContext(KernelObject):
    def __init__(self,budget,period):
        super().__init__(OBJ_SCHED); self._budget=WaveScalar(int(budget)); self._period=WaveScalar(int(period)); self._consumed=WaveScalar(0); self.replenish_at=None
    @property
    def budget(self): return int(self._budget.classical)
    @budget.setter
    def budget(self,v): self._budget=WaveScalar(int(v))
    @property
    def period(self): return int(self._period.classical)
    @period.setter
    def period(self,v): self._period=WaveScalar(int(v))
    @property
    def consumed(self): return int(self._consumed.classical)
    @consumed.setter
    def consumed(self,v): self._consumed=WaveScalar(int(v))
class Untyped(KernelObject):
    def __init__(self,size_bits):
        super().__init__(OBJ_UNTYPED); self._size_bits=WaveScalar(int(size_bits)); self._size=WaveScalar(1<<int(size_bits)); self._used=WaveScalar(0); self.children=[]
    @property
    def size_bits(self): return int(self._size_bits.classical)
    @size_bits.setter
    def size_bits(self,v): self._size_bits=WaveScalar(int(v))
    @property
    def size(self): return int(self._size.classical)
    @size.setter
    def size(self,v): self._size=WaveScalar(int(v))
    @property
    def used(self): return int(self._used.classical)
    @used.setter
    def used(self,v): self._used=WaveScalar(int(v))
class IRQHandler(KernelObject):
    def __init__(self,irq):
        super().__init__(OBJ_IRQ); self._irq=WaveScalar(int(irq)); self.notification=None; self._badge=WaveScalar(0); self.acked=True
    @property
    def irq(self): return int(self._irq.classical)
    @irq.setter
    def irq(self,v): self._irq=WaveScalar(int(v))
    @property
    def badge(self): return int(self._badge.classical)
    @badge.setter
    def badge(self,v): self._badge=WaveScalar(int(v))
class CSpace:
    def __init__(self,slots=16):
        self._capacity=int(slots); self._resident=ResidentArray([0.0]*int(slots)); self._caps={}; self._next_handle=1; self._lock=FieldLock()
    def _handles(self): return [int(v) for v in self._resident.to_list()]
    def _sync(self,handles): self._resident=ResidentArray([float(h) for h in handles])
    @property
    def slots(self): return [self._caps.get(h) if h else None for h in self._handles()]
    def insert(self,cap):
        with self._lock:
            handles=self._handles()
            for i,h in enumerate(handles):
                if h==0:
                    handle=self._next_handle; self._next_handle+=1; self._caps[handle]=cap; handles[i]=handle; self._sync(handles); return i
            return -1
    def lookup(self,slot):
        handles=self._handles()
        if 0<=slot<len(handles):
            h=handles[slot]
            return self._caps.get(h) if h else None
        return None
    def delete(self,slot):
        with self._lock:
            c=self.lookup(slot)
            if c is not None:
                handles=self._handles(); h=handles[slot]; handles[slot]=0; self._sync(handles); self._caps.pop(h,None); c.deleted=True
            return c is not None
    def move(self,src,dst):
        with self._lock:
            c=self.lookup(src)
            if c is None or self.lookup(dst) is not None: return False
            handles=self._handles(); handles[dst]=handles[src]; handles[src]=0; self._sync(handles); return True
    def __len__(self): return sum(1 for h in self._handles() if h)
class Message:
    def __init__(self,words,badge=0,label=0,sender=None):
        self._regs=ResidentArray([float(x) for x in words]); self._badge=WaveScalar(int(badge)); self._label=WaveScalar(int(label)); self.sender=sender
    @property
    def words(self): return [int(v) if float(v).is_integer() else v for v in self._regs.to_list()]
    @words.setter
    def words(self,vals): self._regs=ResidentArray([float(x) for x in vals])
    @property
    def badge(self): return int(self._badge.classical)
    @badge.setter
    def badge(self,v): self._badge=WaveScalar(int(v))
    @property
    def label(self): return int(self._label.classical)
    @label.setter
    def label(self,v): self._label=WaveScalar(int(v))
# task request helpers
def send(ep,words,label=0,timeout=0): return ("send",ep,list(words),int(label),int(timeout))
def call(ep,words,label=0,timeout=0): return ("call",ep,list(words),int(label),int(timeout))
def recv(ep,timeout=0): return ("recv",ep,int(timeout))
def reply_recv(ep,words,label=0,timeout=0): return ("reply_recv",ep,list(words),int(label),int(timeout))
def nb_send(ep,words,label=0): return ("nbsend",ep,list(words),int(label))
def wait(notif,timeout=0): return ("wait",notif,int(timeout))
def signal(notif,badge): return ("signal",notif,int(badge))
def delay(n): return ("delay",int(n))
def do_yield(): return ("yield",)
class _Task:
    _seq=0
    def __init__(self,kernel,gen_fn,name,priority,tcb=None,sched=None):
        _Task._seq+=1; self.kernel=kernel; self.name=name; self._priority=WaveScalar(int(priority))
        self.gen=gen_fn(kernel,self); self.seq=_Task._seq; self.state="ready"; self.wake=None
        self.pending=None; self.result=None; self.done=False; self.tcb=tcb; self.sched=sched; self.reply_cap=None
    @property
    def priority(self): return int(self._priority.classical)
    @priority.setter
    def priority(self,v): self._priority=WaveScalar(int(v))
    @property
    def effective_budget_left(self):
        if self.sched is None: return None
        return self.sched.budget-self.sched.consumed
class Kernel:
    def __init__(self):
        self._clock=FieldClock(); self._tick=WaveScalar(0); self.tasks=[]; self.objects=[]; self._store=ResidentInstanceStore()
    @property
    def tick_count(self): return int(self._tick.classical)
    @tick_count.setter
    def tick_count(self,v): self._tick=WaveScalar(int(v))
    def field_stamp(self): return self._clock.now()
    def _reg(self,o): self.objects.append(o); self._store.register(o.kind+str(o.id), o); return o
    def endpoint_create(self): return self._reg(Endpoint())
    def notification_create(self): return self._reg(Notification())
    def sched_context_create(self,budget,period): return self._reg(SchedContext(budget,period))
    def untyped_create(self,size_bits): return self._reg(Untyped(size_bits))
    def irq_create(self,irq): return self._reg(IRQHandler(irq))
    def tcb_create(self,name="",priority=0,mcp=255,sched=None):
        t=self._reg(TCBObject(name,priority,mcp)); t.sched=sched; return t
    def cspace_create(self,slots=16): return CSpace(slots)
    def cap_for(self,obj,rights=RIGHT_ALL,badge=0): return Cap(obj,rights,badge)
    def mint_cap(self,src_cap,new_rights=None,badge=None,parent_cspace=None):
        rights=src_cap.rights if new_rights is None else (src_cap.rights & int(new_rights))
        c=Cap(src_cap.obj,rights,src_cap.badge if badge is None else int(badge),parent=src_cap)
        src_cap.children.append(c); return c
    def copy_cap(self,src_cap): return self.mint_cap(src_cap)
    def revoke_cap(self,cap):
        n=0
        for ch in list(cap.children):
            n+=1+self.revoke_cap(ch); ch.deleted=True
        cap.children=[]
        return n
    def delete_cap(self,cap): cap.deleted=True; return True
    # notification direct surface
    def signal(self,notif,badge):
        notif.word|=int(badge)
        for t in self.tasks:
            if t.state=="blocked" and t.pending and t.pending[0]=="wait" and t.pending[1] is notif:
                t.result=notif.word; notif.word=0; t.pending=None; t.state="ready"
        return notif.word
    def poll(self,notif):
        w=notif.word; notif.word=0; return w
    def bind_notification(self,tcb,notif): notif.bound_tcb=tcb; return True
    # IRQ surface
    def irq_set_endpoint(self,irq,notif,badge): irq.notification=notif; irq.badge=int(badge); return True
    def irq_trigger(self,irq):
        if irq.notification is None: return False
        self.signal(irq.notification,irq.badge); irq.acked=False; return True
    def irq_ack(self,irq): irq.acked=True; return True
    def irq_clear(self,irq): irq.acked=True; return True
    # untyped retype surface
    def retype(self,untyped,obj_type,number=1):
        if obj_type not in SIZES: return []
        need=SIZES[obj_type]*int(number)
        if untyped.used+need>untyped.size: return []
        out=[]
        for _ in range(int(number)):
            untyped.used+=SIZES[obj_type]
            if obj_type==OBJ_ENDPOINT: o=self.endpoint_create()
            elif obj_type==OBJ_NOTIFICATION: o=self.notification_create()
            elif obj_type==OBJ_TCB: o=self.tcb_create()
            elif obj_type==OBJ_SCHED: o=self.sched_context_create(10,20)
            elif obj_type==OBJ_IRQ: o=self.irq_create(0)
            else: o=self._reg(KernelObject(obj_type))
            untyped.children.append(o); out.append(o)
        return out
    def untyped_free(self,untyped): return untyped.size-untyped.used
    # tasks / scheduling
    def create_task(self,gen_fn,name,priority,tcb=None,sched=None):
        t=_Task(self,gen_fn,name,priority,tcb=tcb,sched=sched or (tcb.sched if tcb else None))
        if tcb: t.priority=tcb.priority
        self.tasks.append(t); return t
    def _deliver(self,ep,msg):
        for t in sorted([x for x in self.tasks if x.state=="blocked" and x.pending and x.pending[0] in ("recv","reply_recv") and x.pending[1] is ep],key=lambda x:(-x.priority,x.seq)):
            is_reply_recv=t.pending[0]=="reply_recv"
            reply_words=t.pending[2] if is_reply_recv else None; reply_label=t.pending[3] if is_reply_recv else 0
            t.result=msg; t.pending=None; t.state="ready"
            if is_reply_recv and t.reply_cap is not None:
                caller=t.reply_cap; t.reply_cap=None
                caller.result=Message(reply_words,badge=0,label=reply_label,sender=t); caller.state="ready"; caller.pending=None
            return t
        ep.enqueue(msg); return None
    def _try(self,t):
        req=t.pending
        if req is None: return True
        k=req[0]
        if k in ("recv","reply_recv"):
            ep=req[1]
            if len(ep):
                msg=ep.dequeue(); t.result=msg
                if k=="reply_recv" and t.reply_cap is not None:
                    caller=t.reply_cap; t.reply_cap=None
                    caller.result=Message(req[2],badge=0,label=req[3],sender=t); caller.state="ready"; caller.pending=None
                return True
        elif k=="wait":
            n=req[1]
            if n.word!=0: t.result=n.word; n.word=0; return True
        return False
    def _handle(self,t,req):
        if req is None: return
        k=req[0]
        if k=="delay":
            if req[1]<=0: return
            t.state="delayed"; t.wake=self.tick_count+req[1]; return
        if k=="yield": return
        if k=="signal": self.signal(req[1],req[2]); t.result=req[1].word; return
        if k=="nbsend":
            ep=req[1]; msg=Message(req[2],badge=0,label=req[3],sender=t)
            r=self._deliver(ep,msg)
            if r is None: ep.discard(msg); t.result=False
            else: t.result=True
            return
        if k in ("send","call"):
            ep=req[1]
            msg=Message(req[2],badge=getattr(t,"badge",0),label=req[3],sender=t)
            receiver=self._deliver(ep,msg)
            if k=="call":
                t.pending=("replywait",ep,req[4]); t.state="blocked"; t.wake=(self.tick_count+req[4]) if req[4]>0 else None
                if req[4]==0: t.state="ready"; t.pending=None; t.result=None
                else:
                    if receiver is not None: receiver.reply_cap=t
            t.result=True if k=="send" else t.result
            return
        if k=="reply_recv" and t.reply_cap is not None:
            caller=t.reply_cap; t.reply_cap=None
            caller.result=Message(req[2],badge=0,label=req[3],sender=t); caller.state="ready"; caller.pending=None
        t.pending=req; timeout=req[-1]
        if self._try(t): t.pending=None; return
        t.state="blocked"; t.wake=(self.tick_count+timeout) if timeout>0 else None
        if timeout==0:
            t.result=Message([],0,0,None) if k in ("recv","reply_recv") else 0; t.pending=None; t.state="ready"
    def _wake_expire(self):
        for t in self.tasks:
            if t.state=="delayed" and t.wake is not None and self.tick_count>=t.wake: t.state="ready"; t.result=None
            elif t.state=="blocked" and t.wake is not None and self.tick_count>=t.wake:
                k=t.pending[0] if t.pending else None
                t.result=Message([],0,0,None) if k in ("recv","reply_recv") else (0 if k=="wait" else None)
                t.pending=None; t.state="ready"
    def _replenish(self):
        for t in self.tasks:
            s=t.sched
            if s and s.replenish_at is not None and self.tick_count>=s.replenish_at:
                s.consumed=0; s.replenish_at=None
                if t.state=="budget_blocked": t.state="ready"
    def start_scheduler(self,max_ticks=10000):
        steps=0
        while steps<max_ticks:
            steps+=1; self._wake_expire(); self._replenish()
            ready=[t for t in self.tasks if not t.done and t.state=="ready"]
            if not ready:
                fut=[t.wake for t in self.tasks if not t.done and t.wake is not None]
                fut+=[t.sched.replenish_at for t in self.tasks if t.sched and t.sched.replenish_at is not None]
                if not fut: break
                nxt=min(fut)
                if nxt>self.tick_count: self.tick_count=nxt
                continue
            top=max(t.priority for t in ready); cand=sorted([t for t in ready if t.priority==top],key=lambda x:x.seq)
            task=cand[0]
            if task.sched is not None and task.sched.consumed>=task.sched.budget:
                task.state="budget_blocked"; task.sched.replenish_at=self.tick_count+task.sched.period; continue
            try: req=task.gen.send(task.result)
            except StopIteration: task.done=True; task.state="done"; task.result=None; self.tick_count+=1; continue
            task.result=None; self._handle(task,req)
            if task.sched is not None: task.sched.consumed+=1
            self.tick_count+=1
        return self.tick_count
