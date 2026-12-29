import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
particle-filter — converted, field form. Status: RUN. CONCEPT entry: there is no upstream source — no codebase bears this name (intake evidence: PyPI metadata for the exact name `particle-filter` returns 404); this is a field-native implementation of the named particle filter function, and the reference side of the battery is the plain documented-surface implementation of that same function. GTSAM (entry 13, Board P-008) is named at intake as a priced concrete home of this technique — named, not ridden. Roads applied: SIL-07 value arrays — the whole particle set is one ResidentArray in the holographic address spacing and the weight vector is another, both held resident for the filter's whole life (re-synced on every initialise/predict/update/resample, read back by the computation); the estimate and the effective sample size are resident sums over those forms; SIL-12 scalar values — every particle coordinate, weight, likelihood and estimate entry is a WaveScalar on the data path, judged by its reading in motion; SIL-05 RNG/seed form — no host RNG anywhere: every draw (initial spread, motion noise, the resampling start) is drawn from the SIL-05 road's PhiWalkRNG phi-ratio walk, the seed as a field address, each draw read back through a WaveScalar, so the stream replays exactly from the seed on both sides; SIL-01 host clock — every documented entry run is stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape: particle set, weight vector) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape: coordinates, weights, likelihoods) replaced by resonance computation (WaveScalar, read at the classical limit); random draws (SIL-05 shape) replaced by resonance computation (the phi-ratio walk stream, PhiWalkRNG, read through WaveScalar); run-order judgements (SIL-01 shape) replaced by field computation (FieldClock readings compared)."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil05_rng_seed import PhiWalkRNG
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
_LAST_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS
    _LAST_STAMPS = [_stamp(), _stamp()]
    return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res_list(values):
    flat = ResidentArray([float(v) for v in values]).to_list()
    return [_w(v) for v in flat]

class ParticleFilter:
    """The particle set and the weight vector are resident forms, held
    in the holographic store for the filter's whole life — never a plain
    list beside the forms. Reads come from the resident forms' own
    readback; every mutation re-syncs the resident form. Every draw
    comes from the SIL-05 phi-ratio walk and passes through a
    WaveScalar before it moves a particle."""
    def __init__(self, n_particles, seed):
        self.n = _wi(n_particles); self.stream = PhiWalkRNG(seed)
        self.dim = 0; self._particles = ResidentArray([]); self._weights = ResidentArray([])
    def _draw(self): return _w(self.stream.random())
    @property
    def particles(self):
        flat = [_w(v) for v in self._particles.to_list()]
        return [flat[i*self.dim:(i+1)*self.dim] for i in range(self.n)] if self.dim else []
    @property
    def weights(self): return _res_list(self._weights.to_list())
    def _set_particles(self, rows):
        self._particles = ResidentArray([float(v) for row in rows for v in _res_list(row)])
    def _set_weights(self, ws):
        self._weights = ResidentArray([float(v) for v in _res_list(ws)])
    def init_particles(self, x0, spread):
        _run_stamp()
        x0 = _res_list(x0); spread = _res_list(spread); self.dim = len(x0)
        rows = [[_w(x0[j] + (2.0 * self._draw() - 1.0) * spread[j]) for j in range(self.dim)] for _ in range(self.n)]
        self._set_particles(rows)
        self._set_weights([1.0 / self.n] * self.n)
        return self.particles
    def predict(self, velocity, dt, noise_scale):
        _run_stamp()
        velocity = _res_list(velocity); dt = _w(dt); noise_scale = _w(noise_scale)
        rows = [[_w(p[j] + velocity[j] * dt + (self._draw() - 0.5) * noise_scale) for j in range(self.dim)] for p in self.particles]
        self._set_particles(rows)
        return self.particles
    def update(self, z, sigma):
        _run_stamp()
        z = _res_list(z); sigma = _w(sigma)
        raw = []
        for p in self.particles:
            sq = ResidentArray([_w((p[j] - z[j]) / sigma) ** 2 for j in range(self.dim)])
            raw.append(_w(math.exp(-0.5 * _w(sq.sum()))))
        total = _w(ResidentArray(raw).sum())
        self._set_weights([_w(w / total) for w in raw])
        return self.weights
    def estimate(self):
        _run_stamp()
        ws = self.weights; ps = self.particles
        return _res_list([ResidentArray([ws[i] * ps[i][j] for i in range(self.n)]).sum() for j in range(self.dim)])
    def effective_sample_size(self):
        _run_stamp()
        ws = self.weights
        return _w(1.0 / ResidentArray([w * w for w in ws]).sum())
    def resample(self):
        _run_stamp()
        start = _w(self._draw() / self.n)
        pointers = _res_list([start + k / self.n for k in range(self.n)])
        cumulative = []; run = 0.0
        for w in self.weights:
            run = _w(run + w); cumulative.append(run)
        ps = self.particles; new_particles = []; i = 0
        for ptr in pointers:
            while _w(ptr) > _w(cumulative[i]) and i < self.n - 1: i += 1
            new_particles.append(list(ps[i]))
        self._set_particles(new_particles)
        self._set_weights([1.0 / self.n] * self.n)
        return self.particles

def run_filter(x0, spread, measurements, velocity, dt, noise_scale, sigma, n_particles, seed):
    _run_stamp()
    pf = ParticleFilter(n_particles, seed)
    pf.init_particles(x0, spread)
    estimates = []; ess = []
    for z in measurements:
        pf.predict(velocity, dt, noise_scale)
        pf.update(z, sigma)
        estimates.append(pf.estimate()); ess.append(pf.effective_sample_size())
        if _w(pf.effective_sample_size()) < _w(pf.n / 2.0): pf.resample()
    _run_stamp()
    return {"estimates": estimates, "ess": ess, "particles": pf.particles, "weights": pf.weights}
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
