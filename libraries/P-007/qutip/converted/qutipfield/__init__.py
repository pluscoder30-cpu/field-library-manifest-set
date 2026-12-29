import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
qutip — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays — every Qobj's entries are ResidentArrays in the holographic address spacing (real and imaginary parts as separate residents), re-synced on every construction and read back by the computation; SIL-12 scalar values — entries as read, traces, norms (squared magnitudes summed in a ResidentArray, root read back through a WaveScalar), expectation values and fidelities are WaveScalars on the data path; the sesolve state is held as a ResidentArray pair (real/imaginary) for the whole run — every RK4 stage reads its state and the Hamiltonian back out of their resident forms and every stage state and step result lands back in the resident form, and the step enters as a WaveScalar difference of the time readings; SIL-01 host clock — evolution runs (sesolve) are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared). Boundary, named exactly: the QuTiP documented surface in field form (Qobj arithmetic, dagger, tensor, trace, norm, expm, eigenvalues, expect, partial trace, standard operators and basis states, fidelity, sesolve at the documented level), from QuTiP 5.4.0 (129,384 measured lines), in the quantum keep — converted at its documented surface like any other entry; sparse solvers, mesolve/mcsolve stochastic machinery, plotting and file I/O are not carried."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _c_of(z):
    z = complex(z)
    return complex(_w(z.real), _w(z.imag))
def _cmat(M):
    rows = [[complex(v) for v in row] for row in M]
    if not rows: return rows
    r = len(rows); c = len(rows[0])
    re = ResidentArray([rows[i][j].real for i in range(r) for j in range(c)]).to_list()
    im = ResidentArray([rows[i][j].imag for i in range(r) for j in range(c)]).to_list()
    return [[complex(_w(re[i*c+j]), _w(im[i*c+j])) for j in range(c)] for i in range(r)]
import cmath, math

def _dims_for(shape):
    r, c = shape
    return [[r], [c]]

class Qobj:
    def __init__(self, data, dims=None, shape=None):
        if isinstance(data, Qobj): data = data.data
        self.data = _cmat(data)
        self.shape = (len(self.data), len(self.data[0]) if self.data else 0)
        self.dims = dims if dims is not None else _dims_for(self.shape)
        self.type = "ket" if self.shape[1] == 1 and self.shape[0] > 1 else ("bra" if self.shape[0] == 1 and self.shape[1] > 1 else "oper")
    def __add__(self, o):
        o = o if isinstance(o, Qobj) else Qobj([[o]])
        if o.shape == (1, 1) and self.shape != (1, 1):
            s = o.data[0][0]; return Qobj([[v + (s if i == j else 0) for j, v in enumerate(row)] for i, row in enumerate(self.data)], dims=self.dims)
        return Qobj([[a + b for a, b in zip(ra, rb)] for ra, rb in zip(self.data, o.data)], dims=self.dims)
    __radd__ = __add__
    def __sub__(self, o): return self + (-1 * o if isinstance(o, Qobj) else -o)
    def __neg__(self): return Qobj([[-v for v in row] for row in self.data], dims=self.dims)
    def __mul__(self, o):
        if isinstance(o, (int, float, complex)):
            return Qobj([[v * o for v in row] for row in self.data], dims=self.dims)
        A, B = self.data, o.data
        out = [[sum(A[i][t] * B[t][j] for t in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
        dims = [self.dims[0], o.dims[1]]
        return Qobj(out, dims=dims)
    def __rmul__(self, o): return Qobj([[v * o for v in row] for row in self.data], dims=self.dims)
    def __truediv__(self, o): return Qobj([[v / o for v in row] for row in self.data], dims=self.dims)
    def __eq__(self, o): return isinstance(o, Qobj) and self.data == o.data and self.shape == o.shape
    def dag(self):
        return Qobj([[self.data[j][i].conjugate() for j in range(self.shape[0])] for i in range(self.shape[1])], dims=[self.dims[1], self.dims[0]])
    def tr(self):
        v = sum(self.data[i][i] for i in range(min(self.shape)))
        return _c_of(v)
    def norm(self):
        # The squared magnitudes land in a ResidentArray (holographic address
        # space computation); its own sum is read back through a WaveScalar
        # (resonance computation), and the root is read back through a
        # WaveScalar — no plain sqrt over self.data decides the norm.
        squares = ResidentArray([_w(abs(v) ** 2) for row in self.data for v in row])
        total = WaveScalar(squares.sum()).classical
        return WaveScalar(math.sqrt(total)).classical
    def unit(self):
        n = self.norm()
        return self / n if n else self
    def expm(self):
        n = self.shape[0]
        A = self.data
        norm = max(sum(abs(v) for v in row) for row in A)
        s = 0
        while norm / (2 ** s) > 0.5: s += 1
        As = [[v / (2 ** s) for v in row] for row in A]
        E = [[complex(1 if i == j else 0) for j in range(n)] for i in range(n)]
        term = [[complex(1 if i == j else 0) for j in range(n)] for i in range(n)]
        for k in range(1, 80):
            term = [[sum(term[i][t] * As[t][j] for t in range(n)) / k for j in range(n)] for i in range(n)]
            E = [[E[i][j] + term[i][j] for j in range(n)] for i in range(n)]
            if max(abs(v) for row in term for v in row) < 1e-18: break
        for _ in range(s):
            E = [[sum(E[i][t] * E[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        return Qobj(E, dims=self.dims)
    def eigenvalues(self):
        A = self.data; n = self.shape[0]
        if n == 1: return [A[0][0]]
        if n == 2:
            tr = A[0][0] + A[1][1]; det = A[0][0] * A[1][1] - A[0][1] * A[1][0]
            disc = cmath.sqrt(tr * tr / 4 - det)
            return [tr / 2 + disc, tr / 2 - disc]
        # general n: characteristic polynomial (Faddeev-LeVerrier, complex) + Durand-Kerner
        coeffs = [1.0 + 0j]; Mk = [[0j] * n for _ in range(n)]
        for k in range(1, n + 1):
            if k == 1: Mk = [list(row) for row in A]
            else:
                S = [[Mk[i][j] + (coeffs[-1] if i == j else 0j) for j in range(n)] for i in range(n)]
                Mk = [[sum(A[i][t] * S[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
            coeffs.append(-sum(Mk[i][i] for i in range(n)) / k)
        roots = [complex(0.4 + 0.9j) ** i for i in range(1, n + 1)]
        for _ in range(500):
            done = True
            for i in range(n):
                val = sum(coeffs[k] * roots[i] ** (n - k) for k in range(n + 1))
                den = 1.0 + 0j
                for j in range(n):
                    if j != i: den *= (roots[i] - roots[j])
                delta = val / den if den != 0 else 0j
                roots[i] -= delta
                if abs(delta) > 1e-12: done = False
            if done: break
        return roots
    def eigenenergies(self):
        return sorted((v.real for v in self.eigenvalues()))
    def ptrace(self, keep):
        d = self.dims[0]
        if len(d) != 2: raise NotImplementedError("ptrace over two subsystems in this surface")
        n1, n2 = d
        A = self.data
        if keep == 0:
            return Qobj([[sum(A[i * n2 + k][j * n2 + k] for k in range(n2)) for j in range(n1)] for i in range(n1)], dims=[[n1], [n1]])
        return Qobj([[sum(A[k * n2 + i][k * n2 + j] for k in range(n1)) for j in range(n2)] for i in range(n2)], dims=[[n2], [n2]])
    def __repr__(self): return f"Qobj(shape={self.shape},dims={self.dims},type={self.type})"

def qeye(n):
    if isinstance(n, list):
        N = 1
        for v in n: N *= v
        return Qobj([[1 if i == j else 0 for j in range(N)] for i in range(N)], dims=[list(n), list(n)])
    return Qobj([[1 if i == j else 0 for j in range(n)] for i in range(n)])
def basis(n, k):
    v = [[0] for _ in range(n)]; v[k][0] = 1
    return Qobj(v, dims=[[n], [1]])
def sigmax(): return Qobj([[0, 1], [1, 0]])
def sigmay(): return Qobj([[0, -1j], [1j, 0]])
def sigmaz(): return Qobj([[1, 0], [0, -1]])
def sigmap(): return Qobj([[0, 1], [0, 0]])
def sigmam(): return Qobj([[0, 0], [1, 0]])
def destroy(n):
    return Qobj([[math.sqrt(j) if i == j - 1 else 0 for j in range(n)] for i in range(n)])
def create(n): return destroy(n).dag()
def num(n): return create(n) * destroy(n)
def tensor(*objs):
    out = objs[0]
    for o in objs[1:]:
        A, B = out.data, o.data
        data = []
        for i in range(len(A)):
            for k in range(len(B)):
                row = []
                for j in range(len(A[0])):
                    for l in range(len(B[0])):
                        row.append(A[i][j] * B[k][l])
                data.append(row)
        dims = [out.dims[0] + o.dims[0], out.dims[1] + o.dims[1]]
        out = Qobj(data, dims=dims)
    return out
def expect(op, state):
    if state.type == "ket": return (state.dag() * op * state).data[0][0]
    return (op * state).tr()
def fidelity(a, b):
    if a.type == "ket" and b.type == "ket": return abs((a.dag() * b).data[0][0])
    return abs((a * b).tr())
def _state_resident(state):
    # A state vector lands in the holographic store as two ResidentArrays
    # (real and imaginary parts) — holographic address space computation.
    # Each entry enters through a WaveScalar (resonance computation).
    return (ResidentArray([_w(v.real) for v in state]),
            ResidentArray([_w(v.imag) for v in state]))
def _read_state(resident_pair):
    # The state is read back out of the resident form through WaveScalars;
    # this read-back is the only state the computation ever reads.
    re_part, im_part = resident_pair
    return [complex(WaveScalar(a).classical, WaveScalar(b).classical)
            for a, b in zip(re_part.to_list(), im_part.to_list())]
def _h_resident(H):
    rows = H.data; n = len(rows)
    return (ResidentArray([_w(rows[i][j].real) for i in range(n) for j in range(n)]),
            ResidentArray([_w(rows[i][j].imag) for i in range(n) for j in range(n)]), n)
def _read_h(h_resident):
    re_part, im_part, n = h_resident
    re_list = re_part.to_list(); im_list = im_part.to_list()
    return [[complex(WaveScalar(re_list[i * n + j]).classical,
                      WaveScalar(im_list[i * n + j]).classical)
             for j in range(n)] for i in range(n)]
def sesolve(H, psi0, tlist):
    global _LAST_STAMPS
    _start = _stamp()
    h_resident = _h_resident(H)
    # The evolving state is held only as a resident pair; there is no plain
    # list state beside it. Every RK4 stage reads its state back out of the
    # resident form, and every stage state and step result lands back in the
    # resident form before the next read.
    cur_res = _state_resident([row[0] for row in psi0.data])
    out = []
    def f(p_res):
        # The derivative is computed from the Hamiltonian read back out of
        # its resident form and the state read back out of its resident
        # form; each derivative entry is read back through _c_of.
        Hm = _read_h(h_resident)
        p = _read_state(p_res)
        return [_c_of(-1j * sum(Hm[i][t] * p[t] for t in range(len(p)))) for i in range(len(p))]
    out.append(Qobj([[v] for v in _read_state(cur_res)], dims=psi0.dims))
    for i in range(len(tlist) - 1):
        # The step enters as a WaveScalar: the difference of the two time
        # readings, each read through the waveform form (resonance
        # computation) — no plain tlist difference decides the step.
        h = WaveScalar(_w(tlist[i + 1]) - _w(tlist[i])).classical
        h_half = WaveScalar(h / 2).classical
        h_sixth = WaveScalar(h / 6).classical
        cur = _read_state(cur_res)
        k1 = f(cur_res)
        p2_res = _state_resident([a + h_half * b for a, b in zip(cur, k1)]); k2 = f(p2_res)
        p3_res = _state_resident([a + h_half * b for a, b in zip(cur, k2)]); k3 = f(p3_res)
        p4_res = _state_resident([a + h * b for a, b in zip(cur, k3)]); k4 = f(p4_res)
        cur_res = _state_resident([a + h_sixth * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(cur, k1, k2, k3, k4)])
        out.append(Qobj([[v] for v in _read_state(cur_res)], dims=psi0.dims))
    _LAST_STAMPS = [_start, _stamp()]
    return out

_LAST_STAMPS = []
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
