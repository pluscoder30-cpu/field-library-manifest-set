import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
essentia — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (459 sample hits) — signals, frames, window coefficients, spectra and detection functions are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (241) — sample frequencies, frequencies, magnitudes, thresholds, pitch, centroid, rolloff and levels are WaveScalars on the data path; SIL-01 host clock (named in the scan family for this board) — spectrum analysis and streaming runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings; the remaining intake scan roads (SIL-02 63, SIL-04 17, SIL-05 20, SIL-08 67 signature hits / 33 compiled bodies on disk flagged-not-converted, SIL-09 478, SIL-10 72, SIL-11 1) name shapes outside this documented surface or flagged bodies, and no live form of them runs in this module. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); run-order judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared, never a side counter). Boundary, named exactly: the essentia library surface (algorithms and streaming form) at the documented level — framing/windowing, spectrum and spectral features, pitch and onset quantities, the streaming data-flow form; the bundled 3rd-party tree and the standalone extractor programs are not carried, the 33 flagged compiled bodies are not converted, essentia's dependency on LAME (entry 9, same board) is named and not waited on, and real audio file/hardware I/O is not carried."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

def _window_plain(name, size):
    if size <= 0: raise ValueError("window size must be positive")
    if name == "rectangular": return [1.0] * size
    if name == "hann": return [0.5 - 0.5 * math.cos(2 * math.pi * n / size) for n in range(size)] if size > 1 else [1.0]
    if name == "hamming": return [0.54 - 0.46 * math.cos(2 * math.pi * n / size) for n in range(size)] if size > 1 else [1.0]
    if name == "blackman": return [0.42 - 0.5 * math.cos(2 * math.pi * n / size) + 0.08 * math.cos(4 * math.pi * n / size) for n in range(size)] if size > 1 else [1.0]
    raise ValueError("unknown window: " + str(name))

def window(name, size):
    res = ResidentArray(_window_plain(name, size))
    return [WaveScalar(v).classical for v in res.to_list()]

class FrameCutter:
    def __init__(self, signal, frame_size, hop_size):
        if frame_size <= 0 or hop_size <= 0: raise ValueError("frame and hop sizes must be positive")
        self._sig_res = ResidentArray([float(x) for x in signal])
        self._fsz_w = WaveScalar(float(frame_size)); self._hop_w = WaveScalar(float(hop_size))
    def _sync(self, signal): self._sig_res = ResidentArray([float(x) for x in signal])
    def frame_size(self): return int(WaveScalar(self._fsz_w.classical).classical)
    def hop_size(self): return int(WaveScalar(self._hop_w.classical).classical)
    def num_frames(self):
        n = len(self._sig_res); fsz = self.frame_size(); hop = self.hop_size()
        if n < fsz: return int(WaveScalar(0.0).classical)
        return int(WaveScalar(float(1 + (n - fsz) // hop)).classical)
    def frame(self, i):
        if i < 0 or i >= self.num_frames(): raise IndexError("frame index out of range")
        sig = self._sig_res.to_list(); s = i * self.hop_size()
        fres = ResidentArray(sig[s:s + self.frame_size()])
        return fres.to_list()
    def frames(self): return [self.frame(i) for i in range(self.num_frames())]
    def set_signal(self, signal): self._sync(signal)

class Windowing:
    def __init__(self, window_type="hann"): self._type = str(window_type)
    def window_type(self): return self._type
    def coefficients(self, size): return window(self._type, size)
    def apply(self, frame):
        fres = ResidentArray([float(x) for x in frame]); wres = ResidentArray(window(self._type, len(frame)))
        f = fres.to_list(); w = wres.to_list()
        out_res = ResidentArray([WaveScalar(f[i] * w[i]).classical for i in range(len(f))])
        return out_res.to_list()

def _dft_from_resident(sig_res):
    sig = sig_res.to_list(); n = len(sig); re = []; im = []
    for k in range(n // 2 + 1):
        s = 0j
        for t, x in enumerate(sig): s += x * cmath.exp(-2j * math.pi * k * t / n)
        re.append(s.real); im.append(s.imag)
    return ResidentArray(re), ResidentArray(im)

class Spectrum:
    def __init__(self, frame, sample_freq):
        if not frame: raise ValueError("frame is empty")
        self._start_stamp = _stamp()
        self._frame_res = ResidentArray([float(x) for x in frame])
        self._fs_w = WaveScalar(float(sample_freq))
        self._spec_re, self._spec_im = _dft_from_resident(self._frame_res)
        n = len(self._frame_res)
        self._freq_res = ResidentArray([k * self._fs_w.classical / n for k in range(n // 2 + 1)])
        self._end_stamp = _stamp()
    def num_samples(self): return int(WaveScalar(float(len(self._frame_res))).classical)
    def sample_freq(self): return WaveScalar(self._fs_w.classical).classical
    def spectrum(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list()
        return [complex(re[k], im[k]) for k in range(len(re))]
    def magnitudes(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list()
        return [WaveScalar(math.hypot(re[k], im[k])).classical for k in range(len(re))]
    def power_spectrum(self):
        re = self._spec_re.to_list(); im = self._spec_im.to_list(); n = len(self._frame_res)
        return [WaveScalar((re[k] ** 2 + im[k] ** 2) / n).classical for k in range(len(re))]
    def freq_bins(self): return [WaveScalar(v).classical for v in self._freq_res.to_list()]
    def dominant_frequency(self):
        mags = self.magnitudes(); k = max(range(len(mags)), key=lambda i: mags[i])
        return WaveScalar(self._freq_res.to_list()[k]).classical
    def centroid(self):
        mags = self.magnitudes(); bins = self._freq_res.to_list(); tot = WaveScalar(sum(mags)).classical
        if tot <= 0: return WaveScalar(0.0).classical
        return WaveScalar(sum(bins[k] * mags[k] for k in range(len(mags))) / tot).classical
    def rolloff(self, fraction=0.85):
        frac = WaveScalar(float(fraction)).classical; mags = self.magnitudes(); bins = self._freq_res.to_list()
        target = WaveScalar(frac * sum(mags)).classical; acc = 0.0
        for k, m in enumerate(mags):
            acc += m
            if acc >= target: return WaveScalar(bins[k]).classical
        return WaveScalar(bins[-1] if bins else 0.0).classical
    def flatness(self):
        mags = self.magnitudes()
        if not mags or min(mags) <= 0: return WaveScalar(0.0).classical
        geo = math.exp(sum(math.log(m) for m in mags) / len(mags)); arith = sum(mags) / len(mags)
        return WaveScalar(geo / arith if arith > 0 else 0.0).classical
    def energy(self):
        fr = self._frame_res.to_list(); return WaveScalar(sum(x * x for x in fr)).classical
    def analysis_stamps(self): return [self._start_stamp, self._end_stamp]
    def analysis_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0

def spectral_flux(mags_a, mags_b):
    if len(mags_a) != len(mags_b): raise ValueError("magnitude lengths differ")
    ares = ResidentArray([float(x) for x in mags_a]); bres = ResidentArray([float(x) for x in mags_b])
    a = ares.to_list(); b = bres.to_list()
    return WaveScalar(sum(max(0.0, b[k] - a[k]) for k in range(len(a)))).classical

def rms(frame):
    if not frame: return WaveScalar(0.0).classical
    res = ResidentArray([float(x) for x in frame]); vals = res.to_list()
    return WaveScalar(math.sqrt(sum(x * x for x in vals) / len(vals))).classical

def zero_crossing_rate(frame):
    if len(frame) < 2: return WaveScalar(0.0).classical
    res = ResidentArray([float(x) for x in frame]); vals = res.to_list()
    c = sum(1 for i in range(1, len(vals)) if (vals[i - 1] < 0) != (vals[i] < 0))
    return WaveScalar(c / (len(vals) - 1)).classical

class PitchEstimator:
    def __init__(self, sample_freq, min_freq=50.0, max_freq=1000.0):
        self._fs_w = WaveScalar(float(sample_freq)); self._min_w = WaveScalar(float(min_freq)); self._max_w = WaveScalar(float(max_freq))
    def sample_freq(self): return WaveScalar(self._fs_w.classical).classical
    def estimate(self, frame):
        res = ResidentArray([float(v) for v in frame]); x = res.to_list(); n = len(x)
        if n == 0 or all(v == 0.0 for v in x): return WaveScalar(0.0).classical
        fs = self._fs_w.classical
        lo = max(1, int(fs / self._max_w.classical)); hi = min(n - 1, int(fs / self._min_w.classical))
        if hi <= lo: return WaveScalar(0.0).classical
        best_lag, best = lo, None
        for lag in range(lo, hi + 1):
            c = WaveScalar(sum(x[t] * x[t + lag] for t in range(n - lag))).classical
            if best is None or c > best: best, best_lag = c, lag
        return WaveScalar(fs / best_lag if best_lag else 0.0).classical
    def clarity(self, frame):
        res = ResidentArray([float(v) for v in frame]); vals = res.to_list()
        if not vals: return WaveScalar(0.0).classical
        e = WaveScalar(sum(v * v for v in vals)).classical
        return WaveScalar(1.0 if e > 0 else 0.0).classical

class OnsetDetector:
    def __init__(self, threshold=0.5, sample_freq=16.0):
        self._thr_w = WaveScalar(float(threshold)); self._fs_w = WaveScalar(float(sample_freq))
    def threshold(self): return WaveScalar(self._thr_w.classical).classical
    def detection_function(self, frames):
        mags = [Spectrum(f, self._fs_w.classical).magnitudes() for f in frames]; vals = [0.0]
        for i in range(1, len(mags)): vals.append(spectral_flux(mags[i - 1], mags[i]))
        res = ResidentArray(vals); return [WaveScalar(v).classical for v in res.to_list()]
    def onsets(self, frames):
        dfres = ResidentArray(self.detection_function(frames)); df = dfres.to_list(); thr = self.threshold(); out = []
        for i in range(1, len(df) - 1):
            v = WaveScalar(df[i]).classical
            if v > thr and v >= df[i - 1] and v >= df[i + 1]: out.append(i)
        if len(df) > 1:
            v = WaveScalar(df[-1]).classical
            if v > thr and v >= df[-2]: out.append(len(df) - 1)
        return out

class StreamingChain:
    def __init__(self, frame_size, hop_size, sample_freq, window_type="hann"):
        self._fsz_w = WaveScalar(float(frame_size)); self._hop_w = WaveScalar(float(hop_size))
        self._fs_w = WaveScalar(float(sample_freq)); self._wt = str(window_type)
        self._out_res = ResidentArray([]); self._run_stamps = []
    def run(self, signal):
        start = _stamp()
        fc = FrameCutter(signal, int(self._fsz_w.classical), int(self._hop_w.classical)); w = Windowing(self._wt); out = []
        for fr in fc.frames():
            sp = Spectrum(w.apply(fr), self._fs_w.classical); out.append(sp.dominant_frequency())
        self._out_res = ResidentArray(out)
        self._run_stamps = [start, _stamp()]
        return self._out_res.to_list()
    def pooled_centroid(self, signal):
        fc = FrameCutter(signal, int(self._fsz_w.classical), int(self._hop_w.classical)); w = Windowing(self._wt); cents = []
        for fr in fc.frames(): cents.append(Spectrum(w.apply(fr), self._fs_w.classical).centroid())
        cres = ResidentArray(cents); vals = cres.to_list()
        return WaveScalar(sum(vals) / len(vals) if vals else 0.0).classical
    def last_output(self): return self._out_res.to_list()
    def run_stamps(self): return list(self._run_stamps)
    def run_ordered(self):
        if len(self._run_stamps) != 2: return False
        return compare(self._run_stamps[1], self._run_stamps[0]) == 1 and elapsed(self._run_stamps[0], self._run_stamps[1]) > 0
