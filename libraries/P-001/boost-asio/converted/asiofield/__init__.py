
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""Boost.Asio core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-001 entry 3): SIL-09 network I/O (325
sample hits) — Asio's own transport logic converts in the motion form;
socket endpoints stand as guest contracts, no host network is claimed;
SIL-07 value arrays (56) — socket buffers and composed-operation
payloads are ResidentArrays in the holographic store, entered through
WaveScalar, re-synced on every write and read back on every read, and
the handler/channel queues are FieldStampQueues whose length is the
loop's live judgement; SIL-12 scalar values (80) — context time and
timer dues are WaveScalars; SIL-10 serialization/hash (75) — composed
payloads are carried as deterministic bytes with re-derived digests,
the digest re-derived from the transferred bytes and compared before
the completion handler runs; SIL-05 RNG/seed (100) — handler and
socket identities drawn from the phi-ratio walk; SIL-01 host clock
(21) — the context clock is the field clock, timers judged on it;
SIL-11 calendar/locale (23) — endpoint labels stand as guest data.
"""
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE
from sil04_thread_lock import FieldStampQueue
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil10_serialization_hash import deterministic_bytes, digest, rederive_digest
from sil12_scalar_values import WaveScalar

SUCCESS = 0
EOF = 2
ABORTED = 125
# Socket endpoints stand as guest contracts (SIL-09): no host network claimed.
GUEST_ENDPOINTS = split_dependencies(
    ["boost-asio"], endpoints=[GuestContract("tcp-endpoint", "guest contract")])

class Endpoint:
    def __init__(self, host, port): self.host=host; self.port=int(port)
    def __repr__(self): return f"{self.host}:{self.port}"
    def __eq__(self,o): return isinstance(o,Endpoint) and (self.host,self.port)==(o.host,o.port)
    def __hash__(self): return hash((self.host,self.port))

class Executor:
    def __init__(self, ctx): self._ctx=ctx
    def context(self): return self._ctx
    def post(self, fn): self._ctx.post(fn)
    def dispatch(self, fn): self._ctx.dispatch(fn)

class Strand:
    """Handlers through a strand run in order, never concurrently; the
    serial order is carried by field stamps (SIL-04 FieldStampQueue)."""
    def __init__(self, ctx):
        self._ctx=ctx; self._queue=FieldStampQueue(clock=FIELD_CLOCK_FINE); self._running=False
    def context(self): return self._ctx
    def post(self, fn): self._enqueue(fn, dispatch=False)
    def dispatch(self, fn): self._enqueue(fn, dispatch=True)
    def _enqueue(self, fn, dispatch):
        def wrapped():
            fn()
            if len(self._queue):
                nxt=self._queue.get(); self._ctx.post(nxt)
            else: self._running=False
        if self._running: self._queue.put(wrapped)
        else:
            self._running=True
            if dispatch: self._ctx.dispatch(wrapped)
            else: self._ctx.post(wrapped)
    def wrap(self, fn):
        def h(*a): self.post(lambda: fn(*a))
        return h

def make_strand(ctx): return Strand(ctx)

class IoContext:
    def __init__(self):
        self._clock=FieldClock()                 # SIL-01: the run's own clock
        self._now=WaveScalar(0)                  # SIL-12
        self._ready=FieldStampQueue(clock=FIELD_CLOCK_FINE)  # SIL-04 ordering
        self._timers=[]; self._stopped=False; self._in_handler=False
        self._executor=Executor(self); self._channels={}
        self._rng=PhiWalkRNG("boost-asio-context")  # SIL-05
        self.identity=self._rng.random()
    def now(self): return int(self._now.classical)
    def field_stamp(self): return self._clock.now()
    def get_executor(self): return self._executor
    def post(self, fn): self._ready.put(fn)
    def dispatch(self, fn):
        if self._in_handler: fn()
        else: self.post(fn)
    def stop(self): self._stopped=True
    def stopped(self): return self._stopped
    def restart(self): self._stopped=False
    def _register_timer(self, t): self._timers.append(t)
    def _channel(self, ep):
        # Channel queues are FieldStampQueues (SIL-04): acceptors and
        # pending connectors enter the stamp queue and are handed out
        # in stamp order; their length is read from the queue itself.
        return self._channels.setdefault(ep, {
            "acceptors": FieldStampQueue(clock=FIELD_CLOCK_FINE),
            "pending": FieldStampQueue(clock=FIELD_CLOCK_FINE)})
    def run(self):
        count=0
        while not self._stopped:
            if len(self._ready):
                fn=self._ready.get()
                self._in_handler=True
                try: fn()
                finally: self._in_handler=False
                count+=1; continue
            live=[t for t in self._timers if t._active]
            if not live: break
            nxt=min(t._due.classical for t in live)
            if nxt>self.now(): self._now=WaveScalar(nxt)
            for t in sorted([t for t in live if t._due.classical<=self.now()], key=lambda t:t._due.classical):
                t._active=False
                for h in t._handlers: self.post(lambda h=h: h(SUCCESS))
            if not len(self._ready): break
        return count
    run_one = run

class SteadyTimer:
    """steady_timer on the field clock (SIL-01/SIL-12)."""
    def __init__(self, ctx, ms=None):
        self._ctx=ctx; self._due=WaveScalar(0); self._active=False; self._handlers=[]
        ctx._register_timer(self)
        if ms is not None: self.expires_after(ms)
    def expires_after(self, ms):
        self._due=WaveScalar(self._ctx.now()+int(ms)); return 1
    def expires_at(self, when): self._due=WaveScalar(int(when)); return 1
    def expiry(self): return int(self._due.classical)
    def async_wait(self, handler):
        self._handlers.append(handler); self._active=True
    def cancel(self):
        n=len(self._handlers)
        if self._active:
            for h in self._handlers: self._ctx.post(lambda h=h: h(ABORTED))
        self._handlers=[]; self._active=False; return n

class _Pipe:
    """A socket buffer held resident (SIL-07): bytes enter the
    ResidentArray through WaveScalar on every write, and every read
    is read back out of the resident form through WaveScalar. No
    plain byte buffer carries the data beside it."""
    def __init__(self):
        self._buf=ResidentArray([])   # SIL-07 resident buffer
        self.peer=None; self.closed=False
    def _values(self):
        return [int(WaveScalar(v).classical) for v in self._buf.to_list()]
    def write_bytes(self, data):
        entered=[WaveScalar(float(b)).classical for b in data]
        self._buf=ResidentArray(self._buf.to_list()+entered)
    def read_bytes(self, n):
        values=self._values()
        chunk=values[:n]
        self._buf=ResidentArray([float(v) for v in values[len(chunk):]])
        return bytes(chunk)
    def __len__(self): return len(self._buf)

class TcpSocket:
    """Socket surface at its label: guest-contract endpoints (SIL-09)."""
    def __init__(self, ctx):
        self._ctx=ctx; self._pipe=None; self._endpoint=None
        self.identity=ctx._rng.random()  # SIL-05
    def is_open(self): return self._pipe is not None
    def remote_endpoint(self): return self._endpoint
    def async_connect(self, ep, handler):
        ch=self._ctx._channel(ep); pipe=_Pipe()
        if len(ch["acceptors"]):
            acc, ah = ch["acceptors"].get()
            peer=TcpSocket(self._ctx); peer._pipe=_Pipe()
            pipe.peer=peer._pipe; peer._pipe.peer=pipe
            self._pipe=pipe; self._endpoint=ep; peer._endpoint=ep
            self._ctx.post(lambda: handler(SUCCESS))
            self._ctx.post(lambda ah=ah, peer=peer: ah(SUCCESS, peer))
        else:
            ch["pending"].put((self, handler, pipe))
    def async_write_some(self, data, handler):
        data=bytes(data)
        def op():
            if self._pipe is None or self._pipe.peer is None: handler(ABORTED,0); return
            self._pipe.peer.write_bytes(data)
            handler(SUCCESS, len(data))
        self._ctx.post(op)
    def async_read_some(self, n, handler):
        def op():
            if self._pipe is None: handler(ABORTED, b""); return
            if len(self._pipe):
                handler(SUCCESS, self._pipe.read_bytes(n))
            elif self._pipe.closed: handler(EOF, b"")
            else: handler(SUCCESS, b"")
        self._ctx.post(op)
    def close(self):
        if self._pipe is not None: self._pipe.closed=True
        self._pipe=None

class TcpAcceptor:
    def __init__(self, ctx, ep):
        self._ctx=ctx; self._endpoint=ep; self._ch=ctx._channel(ep)
    def async_accept(self, handler):
        ch=self._ch
        if len(ch["pending"]):
            sock, sh, pipe = ch["pending"].get()
            peer=TcpSocket(self._ctx); peer._pipe=_Pipe()
            pipe.peer=peer._pipe; peer._pipe.peer=pipe
            sock._pipe=pipe; sock._endpoint=self._endpoint; peer._endpoint=self._endpoint
            self._ctx.post(lambda: sh(SUCCESS))
            self._ctx.post(lambda: handler(SUCCESS, peer))
        else:
            ch["acceptors"].put((self, handler))

def async_write(sock, data, handler):
    data=bytes(data)
    # SIL-10/SIL-07: the payload enters a ResidentArray through
    # WaveScalar; its identity is the digest of its deterministic
    # bytes, re-derived from the transferred bytes at completion and
    # compared before the completion handler runs.
    payload=ResidentArray([WaveScalar(float(b)).classical for b in data])
    expected=digest(deterministic_bytes([int(b) for b in data]))
    sent=ResidentArray([])
    def step(off):
        nonlocal sent
        values=[int(WaveScalar(v).classical) for v in payload.to_list()]
        if off>=len(values):
            transferred=[int(WaveScalar(v).classical) for v in sent.to_list()]
            if rederive_digest(deterministic_bytes(transferred))!=expected:
                handler(ABORTED, len(transferred)); return
            handler(SUCCESS, len(transferred)); return
        chunk=bytes(values[off:])
        def on_written(ec, n, off=off, chunk=chunk):
            nonlocal sent
            if ec!=SUCCESS: handler(ec, off); return
            sent=ResidentArray(sent.to_list()+[float(b) for b in chunk[:n]])
            step(off+n)
        sock.async_write_some(chunk, on_written)
    step(0)

def async_read(sock, n, handler):
    # The composed read buffer is a ResidentArray (SIL-07): chunks
    # enter it through WaveScalar and the result is read back out of
    # the resident form through WaveScalar.
    buf=ResidentArray([])
    def step():
        nonlocal buf
        values=[int(WaveScalar(v).classical) for v in buf.to_list()]
        if len(values)>=n: handler(SUCCESS, bytes(values[:n])); return
        def on_read(ec, chunk):
            nonlocal buf
            if ec!=SUCCESS:
                handler(ec, bytes([int(WaveScalar(v).classical) for v in buf.to_list()])); return
            if not chunk:
                handler(EOF, bytes([int(WaveScalar(v).classical) for v in buf.to_list()])); return
            buf=ResidentArray(buf.to_list()+[WaveScalar(float(b)).classical for b in chunk])
            step()
        sock.async_read_some(n-len(values), on_read)
    step()
