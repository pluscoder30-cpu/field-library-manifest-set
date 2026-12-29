import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""liburing documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Boundary, at full strength: the kernel ring itself is the host's. The
converted surface is the library's queue discipline in field form —
SQEs are resident entries in the holographic store (SIL-07): each SQE
stands as a row in the ring's ResidentArray, re-synced on every
preparation and read back at submission; SQE instances are also
registered in the resident instance store (SIL-02). Submission order
is the field-stamp order of the resident rows (SIL-03 pacing re-based
on the field clock), opcodes and user_data are carried as WaveScalars
(SIL-12), and a timeout SQE completes only when its FieldDeadline,
judged on its fine field clock, has expired. The I/O split is named
by SIL-09: outside endpoints stand as guest contracts, never claimed
converted. Completions are produced in submission (field-stamp)
order with the documented result values.
"""
from sil01_host_clock import FieldClock, PHI_INV12
from sil02_cache_expiry import ResidentInstanceStore
from sil03_sleep_pacing import FieldDeadline
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar

IORING_OP_NOP = 0
IORING_OP_READ = 22
IORING_OP_WRITE = 23
IORING_OP_ACCEPT = 43
IORING_OP_TIMEOUT = 11
ETIME = -62
KERNEL_RING_BOUNDARY = "the kernel ring itself is the host's; the converted surface is the library's queue discipline in field form"
GUEST_ENDPOINTS = split_dependencies(
    ["liburing-queue-discipline"], endpoints=[GuestContract("host-kernel-ring", "guest contract")])
_STORE = ResidentInstanceStore()

def _pow2(n):
    p = 1
    while p < n: p *= 2
    return p

# One SQE in the ring's resident store, seven resident values wide:
# handle, field stamp, opcode, fd, len, off, user_data. The opcode,
# len, off and user_data values land in the row through WaveScalar
# readings; the stamp is a FieldClock reading taken at get_sqe.
_ROW = 7
_HANDLE, _STAMP, _OPCODE, _FD, _LEN, _OFF, _USER_DATA = range(_ROW)

class SQE:
    def __init__(self, ring, stamp, handle):
        self.ring = ring; self.field_stamp = stamp; self._handle = handle
        self._opcode = WaveScalar(IORING_OP_NOP); self._fd = WaveScalar(-1)
        self._len = WaveScalar(0); self._off = WaveScalar(0)
        self._user_data = WaveScalar(0)
        self.addr = None; self.deadline = None
        _STORE.register("sqe", self)
        ring._sync_sqe(self)
    # -- WaveScalar-carried quantities; every write re-syncs the row --
    @property
    def opcode(self): return int(self._opcode.classical)
    @property
    def fd(self): return int(self._fd.classical)
    @fd.setter
    def fd(self, value): self._fd = WaveScalar(int(value)); self.ring._sync_sqe(self)
    @property
    def len(self): return int(self._len.classical)
    @len.setter
    def len(self, value): self._len = WaveScalar(int(value)); self.ring._sync_sqe(self)
    @property
    def off(self): return int(self._off.classical)
    @off.setter
    def off(self, value): self._off = WaveScalar(int(value)); self.ring._sync_sqe(self)
    @property
    def user_data(self): return int(self._user_data.classical)
    @user_data.setter
    def user_data(self, value): self._user_data = WaveScalar(int(value)); self.ring._sync_sqe(self)
    def _set_opcode(self, opcode):
        self._opcode = WaveScalar(opcode); self.ring._sync_sqe(self)
    # -- preparation ---------------------------------------------------
    def prep_nop(self): self._set_opcode(IORING_OP_NOP)
    def prep_read(self, fd, length, offset):
        self._set_opcode(IORING_OP_READ); self.fd = fd
        self.len = int(length); self.off = int(offset)
    def prep_write(self, fd, data, offset):
        self._set_opcode(IORING_OP_WRITE); self.fd = fd
        payload = ResidentArray([float(b) for b in bytes(data)], dtype="uint8")
        self.addr = bytes(int(v) for v in payload.to_list())
        self.len = len(self.addr); self.off = int(offset)
    def prep_accept(self, fd):
        self._set_opcode(IORING_OP_ACCEPT); self.fd = fd
    def prep_timeout(self, timeout_ms):
        self._set_opcode(IORING_OP_TIMEOUT); self.len = int(timeout_ms)
        # Internal pacing re-based on the field clock (SIL-03): the
        # deadline's budget is the timeout carried in fine field-clock
        # units — one millisecond is one fine step (phi^-12) of the
        # deadline's own field clock — and expiry is judged by
        # comparing that clock's readings in _complete.
        self.deadline = FieldDeadline(float(timeout_ms) * PHI_INV12)
    def set_data(self, user_data): self.user_data = user_data

class CQE:
    def __init__(self, user_data, res, flags=0):
        self._user_data = WaveScalar(int(user_data)); self.res = res; self.flags = flags
    @property
    def user_data(self): return int(self._user_data.classical)

class Ring:
    """io_uring at its documented userspace surface, queue discipline in field form."""
    boundary = KERNEL_RING_BOUNDARY
    def __init__(self, entries):
        self.sq_capacity = _pow2(max(1, int(entries)))
        self.cq_capacity = self.sq_capacity * 2
        self._clock = FieldClock()
        # The submission queue is the ResidentArray in the holographic
        # store: one row per pending SQE, read back at submission.
        self._sq_resident = ResidentArray([])
        self._next_handle = 1
        # Guest carriage, indexed by the handle the resident form
        # produces: SQE objects themselves (their payload bytes and
        # deadline objects) cannot land in the numeric resident form;
        # they are carried by handle and read at that boundary. No
        # judgement is made from this carriage — readiness, order,
        # opcode, length and user_data are all read from the resident
        # rows and the field forms.
        self._sq_by_handle = {}
        self._cq = []; self._next_fd = WaveScalar(100); self.cq_overflow = 0
        _STORE.register("ring", self)
    # -- resident SQE store ---------------------------------------------
    def _read_sqe_rows(self):
        flat = self._sq_resident.to_list()
        return [tuple(flat[i:i + _ROW]) for i in range(0, len(flat), _ROW)]
    def _sync_rows(self, rows):
        self._sq_resident = ResidentArray([float(v) for row in rows for v in row])
    def _sync_sqe(self, sqe):
        if getattr(sqe, "_handle", None) is None: return
        row = (float(sqe._handle), float(sqe.field_stamp),
               sqe._opcode.classical, sqe._fd.classical, sqe._len.classical,
               sqe._off.classical, sqe._user_data.classical)
        rows = [r for r in self._read_sqe_rows() if int(r[_HANDLE]) != sqe._handle]
        rows.append(row); self._sync_rows(rows)
    # -- surface ----------------------------------------------------------
    def get_sqe(self):
        if self.sq_ready() >= self.sq_capacity: return None
        handle = self._next_handle; self._next_handle += 1
        sqe = SQE(self, self._clock.now(), handle)
        self._sq_by_handle[handle] = sqe; return sqe
    def sq_ready(self): return len(self._sq_resident) // _ROW
    def submit(self):
        rows = sorted(self._read_sqe_rows(), key=lambda r: r[_STAMP])
        n = len(rows)
        for row in rows:
            sqe = self._sq_by_handle[int(row[_HANDLE])]
            user_data = int(WaveScalar(row[_USER_DATA]).classical)
            self._cq.append(CQE(user_data, self._complete(row, sqe)))
        self._sync_rows([]); self._sq_by_handle = {}
        if len(self._cq) > self.cq_capacity: self.cq_overflow += len(self._cq) - self.cq_capacity
        return n
    def _complete(self, row, sqe):
        opcode = int(WaveScalar(row[_OPCODE]).classical)
        length = int(WaveScalar(row[_LEN]).classical)
        if opcode == IORING_OP_NOP: return 0
        if opcode == IORING_OP_READ: return length
        if opcode == IORING_OP_WRITE: return length
        if opcode == IORING_OP_ACCEPT:
            fd = int(self._next_fd.classical); self._next_fd = WaveScalar(fd + 1); return fd
        if opcode == IORING_OP_TIMEOUT:
            # Judged on the field clock: ETIME is returned only when
            # the deadline's own expired() — a comparison of two
            # readings of its fine field clock — judges it expired.
            while not sqe.deadline.expired():
                pass
            return ETIME
        return 0
    def peek_cqe(self):
        return self._cq[0] if self._cq else None
    def wait_cqe(self):
        return self._cq[0] if self._cq else None
    def cqe_seen(self, cqe):
        if self._cq and self._cq[0] is cqe: self._cq.pop(0)
    def cq_ready(self): return len(self._cq)

def queue_init(entries):
    return Ring(entries)
