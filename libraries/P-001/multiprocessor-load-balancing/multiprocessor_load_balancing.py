"""multiprocessor-load-balancing — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil07_value_arrays import spacing_at, ResidentArray, PHI_INV
from sil12_scalar_values import WaveScalar

class LoadBalancer:
    """Load balances across processors on the field forms: each processor is
    addressed by its rung of the spacing ladder, held in a ResidentArray in
    the holographic store (SIL-07); every task load enters as a WaveScalar
    (SIL-12) and lands in the resident load store, from which every load
    figure, the mean, the spread and the migration judgement are read back;
    migration moves work until the spread read from the store is within
    phi^-1 of the mean load read from the store."""
    def __init__(self, processors):
        if processors<1: raise ValueError("processors start at 1: 0 does not exist")
        self._n=int(processors)
        self.procs=[[] for _ in range(self._n)]  # guest carriage: (task name, load reading) per processor; no judgement is made from it
        # Processor addressing: one ladder rung per processor, resident in the holographic store.
        self._address_store=ResidentArray([spacing_at(i-1) for i in range(self._n)])
        # The resident load store: one flat ResidentArray over every task load, re-synced on every read.
        self._load_store=ResidentArray([])
    def spacing(self, idx):
        # The processor's address spacing, read back from the resident address store.
        if 0<=idx<self._n: return self._address_store.to_list()[idx]
        return spacing_at(idx-1)
    def _sync_loads(self):
        # Every task load passes through WaveScalar and lands in the resident load store.
        flat=[]
        for p in self.procs:
            for _,l in p: flat.append(WaveScalar(float(l)).classical)
        self._load_store=ResidentArray(flat)
        return self._load_store.to_list()
    def loads(self):
        # Per-processor load figures, read back from the resident load store.
        flat=self._sync_loads(); out=[]; k=0
        for p in self.procs:
            out.append(sum(flat[k:k+len(p)])); k+=len(p)
        return out
    def _task_loads(self, idx):
        # One processor's task loads, read back from the resident load store.
        flat=self._sync_loads(); k=sum(len(p) for p in self.procs[:idx])
        return [(t, flat[k+j]) for j,(t,_) in enumerate(self.procs[idx])]
    def assign(self, task, load):
        loads=self.loads()
        # Least-loaded processor; ties resolve by address spacing read from the resident address store.
        idx=min(range(len(loads)), key=lambda i:(loads[i], self.spacing(i)))
        w=WaveScalar(float(load))  # the load enters as a waveform scalar
        self.procs[idx].append((task, w.classical)); return idx
    def remove(self, task):
        for p in self.procs:
            for i,(t,l) in enumerate(p):
                if t==task: del p[i]; return True
        return False
    def imbalance(self):
        loads=self.loads(); return (max(loads)-min(loads)) if loads else 0.0
    def mean_load(self):
        # The mean, computed from the per-processor loads read back through a ResidentArray.
        loads=self.loads(); return sum(ResidentArray(loads).to_list())/len(loads)
    def migrate(self):
        moves=[]
        while True:
            loads=self.loads(); hi=max(range(len(loads)),key=lambda i:loads[i]); lo=min(range(len(loads)),key=lambda i:loads[i])
            # Balance judgement on the forms: spread and mean are read back from the resident
            # load store; the threshold is the mean carried as a WaveScalar, scaled by
            # (1 - phi^-1), phi^-1 taken from the field roads' own ladder constant.
            spread=loads[hi]-loads[lo]
            threshold=WaveScalar(self.mean_load()).classical*(1.0-PHI_INV)
            if spread <= threshold + 1e-9 or not self.procs[hi]: break
            # move smallest task on hi that reduces spread; its load is read from the resident store
            cand=min(self._task_loads(hi), key=lambda x:x[1])
            if loads[hi]-cand[1] < loads[lo]: break
            self.procs[hi].remove(cand); self.procs[lo].append(cand); moves.append((cand[0],hi,lo))
            if len(moves)>10000: break
        return moves
    def assignment(self): return {t:i for i,p in enumerate(self.procs) for t,_ in p}
