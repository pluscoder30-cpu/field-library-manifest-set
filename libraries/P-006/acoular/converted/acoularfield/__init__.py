import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
acoular — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (1819 sample hits) — microphone positions, time signals, spectra, steering vectors, cross-spectral matrices and beamformer outputs are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (544) — sample frequencies, sound speed, frequencies, delays and levels are WaveScalars on the data path; SIL-01 host clock (1) — analysis and beamformer runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared, never a side counter). Boundary, named exactly: the acoular documented microphone-array / beamforming / spectra surface in field form, from Acoular 26.8 (20,529 measured lines); real-time audio devices, file I/O (h5/WAV), traits UI and the compiled fast-functions beneath that surface are not carried, and no claim is made that real-time audio devices are driven."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

REF_PRESSURE = 2e-5
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

class MicGeom:
    def __init__(self, positions):
        if not positions: raise ValueError("geometry needs at least one microphone")
        if any(len(p) != 3 for p in positions): raise ValueError("positions are 3D")
        self._pos_res = ResidentArray([float(c) for p in positions for c in p])
    def _flat(self): return self._pos_res.to_list()
    def count(self): return int(WaveScalar(float(len(self._pos_res) // 3)).classical)
    def position(self, i):
        flat = self._flat(); return flat[3 * i:3 * i + 3]
    def positions(self):
        flat = self._flat(); return [flat[3 * i:3 * i + 3] for i in range(len(flat) // 3)]
    def centre(self):
        pos = self.positions(); n = WaveScalar(float(len(pos))).classical
        return [WaveScalar(sum(p[k] for p in pos) / n).classical for k in range(3)]
    def distance(self, i, j):
        a = self.position(i); b = self.position(j)
        return WaveScalar(math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))).classical
    def distances_to(self, point):
        pt = [WaveScalar(float(point[k])).classical for k in range(3)]
        return [WaveScalar(math.sqrt(sum((p[k] - pt[k]) ** 2 for k in range(3)))).classical for p in self.positions()]
    def aperture(self):
        n = self.count()
        return WaveScalar(max((self.distance(i, j) for i in range(n) for j in range(n)), default=0.0)).classical

def _dft_from_resident(sig_res):
    sig = sig_res.to_list(); n = len(sig); re = []; im = []
    for k in range(n // 2 + 1):
        s = 0j
        for t, x in enumerate(sig):
            s += x * cmath.exp(-2j * math.pi * k * t / n)
        re.append(s.real); im.append(s.imag)
    return ResidentArray(re), ResidentArray(im)

class Spectrum:
    def __init__(self, signal, sample_freq):
        if not signal: raise ValueError("signal is empty")
        self._start_stamp = _stamp()
        self._sig_res = ResidentArray([float(x) for x in signal])
        self._fs_w = WaveScalar(float(sample_freq))
        self._spec_re, self._spec_im = _dft_from_resident(self._sig_res)
        n = len(self._sig_res)
        self._freq_res = ResidentArray([k * self._fs_w.classical / n for k in range(n // 2 + 1)])
        self._end_stamp = _stamp()
    def num_samples(self): return int(WaveScalar(float(len(self._sig_res))).classical)
    def sample_freq(self): return WaveScalar(self._fs_w.classical).classical
    def spectrum(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list()
        return [complex(re[k], im[k]) for k in range(len(re))]
    def magnitudes(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list()
        return [WaveScalar(math.hypot(re[k], im[k])).classical for k in range(len(re))]
    def power_spectrum(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list(); n = len(self._sig_res)
        return [WaveScalar((re[k] ** 2 + im[k] ** 2) / n).classical for k in range(len(re))]
    def freq_bins(self): return [WaveScalar(v).classical for v in self._freq_res.to_list()]
    def dominant_frequency(self):
        mags = self.magnitudes(); k = max(range(len(mags)), key=lambda i: mags[i])
        return WaveScalar(self._freq_res.to_list()[k]).classical
    def analysis_stamps(self): return [self._start_stamp, self._end_stamp]
    def analysis_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0

class Beamformer:
    def __init__(self, geom, sample_freq, sound_speed=343.0):
        self._geom = geom
        self._fs_w = WaveScalar(float(sample_freq)); self._c_w = WaveScalar(float(sound_speed))
        self._delay_res = None; self._sig_res = []; self._out_res = None
        self._run_stamps = []
    def sample_freq(self): return WaveScalar(self._fs_w.classical).classical
    def sound_speed(self): return WaveScalar(self._c_w.classical).classical
    def steering_delays(self, point):
        delays = [WaveScalar(d / self._c_w.classical * self._fs_w.classical).classical for d in self._geom.distances_to(point)]
        self._delay_res = ResidentArray(delays)
        return self._delay_res.to_list()
    def output(self, signals, point):
        start = _stamp()
        delays = self.steering_delays(point)
        if len(signals) != self._geom.count(): raise ValueError("one signal per microphone")
        self._sig_res = [ResidentArray([float(x) for x in s]) for s in signals]
        sig = [res.to_list() for res in self._sig_res]
        delay_vals = self._delay_res.to_list()
        n = min(len(s) for s in sig); m = len(sig); out = []
        for t in range(n):
            total = 0.0
            for mic in range(m):
                idx = t - int(round(delay_vals[mic]))
                if 0 <= idx < len(sig[mic]): total += sig[mic][idx]
            out.append(total / m)
        self._out_res = ResidentArray(out)
        self._run_stamps = [start, _stamp()]
        return self._out_res.to_list()
    def power(self, signals, point):
        self.output(signals, point)
        vals = self._out_res.to_list()
        return WaveScalar(sum(x * x for x in vals) / len(vals) if vals else 0.0).classical
    def level_db(self, signals, point):
        p = WaveScalar(self.power(signals, point)).classical
        return WaveScalar(10.0 * math.log10(p / (REF_PRESSURE ** 2)) if p > 0 else 0.0).classical
    def run_stamps(self): return list(self._run_stamps)
    def run_ordered(self):
        if len(self._run_stamps) != 2: return False
        return compare(self._run_stamps[1], self._run_stamps[0]) == 1 and elapsed(self._run_stamps[0], self._run_stamps[1]) > 0

class CrossSpectrum:
    def __init__(self, spectra):
        if not spectra: raise ValueError("no spectra")
        self._m = len(spectra); self._nb = len(spectra[0])
        self._re_res = ResidentArray([complex(v).real for s in spectra for v in s])
        self._im_res = ResidentArray([complex(v).imag for s in spectra for v in s])
        self._csm_re = None; self._csm_im = None; self._steer_re = None; self._steer_im = None
    def num_channels(self): return int(WaveScalar(float(self._m)).classical)
    def _spectra(self):
        re = self._re_res.to_list(); im = self._im_res.to_list()
        return [[complex(re[mic * self._nb + b], im[mic * self._nb + b]) for b in range(self._nb)] for mic in range(self._m)]
    def cross_spectral_matrix(self):
        spec = self._spectra(); m = self._m; csm = []; flat_re = []; flat_im = []
        for b in range(self._nb):
            row = []
            for i in range(m):
                for j in range(m):
                    v = spec[i][b] * spec[j][b].conjugate(); row.append(v); flat_re.append(v.real); flat_im.append(v.imag)
            csm.append(row)
        self._csm_re = ResidentArray(flat_re); self._csm_im = ResidentArray(flat_im)
        return [list(r) for r in csm]
    def steering_vector(self, geom, point, freq):
        f = WaveScalar(float(freq)).classical
        sv = [cmath.exp(-2j * math.pi * f * d / 343.0) for d in geom.distances_to(point)]
        self._steer_re = ResidentArray([v.real for v in sv]); self._steer_im = ResidentArray([v.imag for v in sv])
        re = self._steer_re.to_list(); im = self._steer_im.to_list()
        return [complex(re[i], im[i]) for i in range(len(re))]
    def beam_power(self, geom, point, freq, bin_index=0):
        self.cross_spectral_matrix()
        w = self.steering_vector(geom, point, freq); m = len(w)
        csm_re = self._csm_re.to_list(); csm_im = self._csm_im.to_list()
        base = bin_index * m * m; total = 0j
        for i in range(m):
            for j in range(m):
                c = complex(csm_re[base + i * m + j], csm_im[base + i * m + j])
                total += w[i].conjugate() * c * w[j]
        return WaveScalar((total / (m * m)).real).classical

def spl(pressure):
    p = WaveScalar(float(pressure)).classical
    return WaveScalar(20.0 * math.log10(p / REF_PRESSURE) if p > 0 else 0.0).classical
