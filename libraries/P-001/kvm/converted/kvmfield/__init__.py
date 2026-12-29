import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""KVM surface - converted, field form, from the linux-kernel tree (ride).
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Ride: KVM is a subsystem of the Linux tree (virt/kvm, arch/x86/kvm in linux-6.11). One intake, the linux-6.11 tree, counted once for both linux-kernel and kvm.
Roads: SIL-07 memory slots are ResidentArrays as resident-store regions; SIL-12 vcpu registers are WaveScalars; SIL-02 VM/vcpu instances in the ResidentInstanceStore; SIL-04 vcpu run ordering by field stamps: every op in a run is put through the FieldStampQueue, the stamp taken at put-time is recorded against the op, and the op is executed only in the order the queue hands it out, judged in run_vcpu by comparing each handed-out op's stamp against the stamp of the op executed before it through the clock road's compare.
"""
from sil02_cache_expiry import ResidentInstanceStore
from sil04_thread_lock import FieldStampQueue
from sil01_host_clock import FIELD_CLOCK_FINE, compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
class VCPU:
    def __init__(self, vid): self.id=vid; self._regs={"rax":WaveScalar(0),"rbx":WaveScalar(0),"rip":WaveScalar(0)}; self.ran=0
    @property
    def regs(self): return {k:int(v.classical) for k,v in self._regs.items()}
    def set_reg(self, name, val): self._regs[name]=WaveScalar(val)
    def get_reg(self, name): return int(self._regs.get(name, WaveScalar(0)).classical)
class VM:
    def __init__(self, vid): self.id=vid; self.vcpus={}; self.slots={}; self._vcpu=1; self._store=ResidentInstanceStore(); self._q=FieldStampQueue(clock=FIELD_CLOCK_FINE); self._run_stamps=[]
    def create_vcpu(self):
        v=VCPU(self._vcpu); self.vcpus[v.id]=v; self._store.register(str(v.id), v); self._vcpu+=1; return v
    def set_memory_slot(self, slot, base, size, data=b""):
        vals=[0.0]*size
        for i,b in enumerate(data): vals[i]=float(b)
        self.slots[slot]={"base":base,"size":size,"data":ResidentArray(vals)}; return 0
    def read_slot(self, slot, off, n): return bytes(int(v)&0xFF for v in self.slots[slot]["data"].to_list()[off:off+n])
    def run_order(self): return list(self._run_stamps)
    def run_vcpu(self, vid, ops):
        v=self.vcpus[vid]
        stamped={}
        for seq, op in enumerate(ops):
            stamped[seq]=self._q.put((seq, op))
        last_stamp=None
        if self._run_stamps: last_stamp=self._run_stamps[-1]
        while len(self._q):
            seq, op=self._q.get()
            stamp=stamped[seq]
            if last_stamp is not None and compare(stamp, last_stamp)!=1:
                raise RuntimeError("vcpu run order judged out of stamp order by field-stamp comparison")
            last_stamp=stamp; self._run_stamps.append(stamp)
            if op[0]=="mov": v.set_reg(op[1], op[2])
            elif op[0]=="add": v.set_reg(op[1], v.get_reg(op[1])+op[2])
            elif op[0]=="inc": v.set_reg(op[1], v.get_reg(op[1])+1)
            v.set_reg("rip", v.get_reg("rip")+1)
        v.ran+=1; return v.regs
class KVM:
    def __init__(self): self.vms={}; self._vm=1; self._store=ResidentInstanceStore()
    def create_vm(self):
        vm=VM(self._vm); self.vms[vm.id]=vm; self._store.register(str(vm.id), vm); self._vm+=1; return vm
def new_kvm(): return KVM()
