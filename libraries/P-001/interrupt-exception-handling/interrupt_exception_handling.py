"""interrupt-exception-handling — field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN."""

import sys as _sys
from pathlib import Path as _P
_r = _P(__file__).resolve().parents[3] / "board-000" / "roads"
if str(_r) not in _sys.path: _sys.path.insert(0, str(_r))

from sil01_host_clock import FieldClock
class InterruptController:
    """Interrupts actually dispatch: pending vectors fire in priority order on the field clock."""
    def __init__(self): self.clock=FieldClock(); self.handlers={}; self.pending=[]; self.masked=set(); self.log=[]
    def register(self, vector, handler, priority=1): self.handlers[vector]=(handler,priority)
    def mask(self, vector): self.masked.add(vector)
    def unmask(self, vector): self.masked.discard(vector)
    def raise_interrupt(self, vector, payload=None):
        if vector not in self.handlers: raise KeyError(vector)
        stamp=self.clock.now(); self.pending.append((vector,payload,stamp)); return stamp
    def dispatch(self):
        fired=[]
        pending=sorted([p for p in self.pending if p[0] not in self.masked],
                       key=lambda p: (-self.handlers[p[0]][1], p[2]))
        held=[p for p in self.pending if p[0] in self.masked]
        for vector,payload,stamp in pending:
            result=self.handlers[vector][0](payload); entry=(vector,payload,result); self.log.append(entry); fired.append(entry)
        self.pending=held; return fired
    def pending_count(self): return len(self.pending)
class ExceptionTable:
    """Exceptions dispatch to the registered handler for their type (nearest ancestor)."""
    def __init__(self): self.handlers={}
    def register(self, exc_type, handler): self.handlers[exc_type]=handler
    def handle(self, exc):
        for cls in type(exc).__mro__:
            if cls in self.handlers: return self.handlers[cls](exc)
        raise exc
    def run_protected(self, fn, *a, **k):
        try: return ("ok", fn(*a, **k))
        except Exception as e: return ("handled", self.handle(e))
