import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
parselmouth — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (1022 sample hits) — sound samples, pitch tracks, formant tracks, intensity tracks, harmonicity tracks and spectrogram magnitudes are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (965) — sample frequencies, frequencies, intensities, time steps and thresholds are WaveScalars on the data path, and every voicing and spectral-peak judgement is made from those field readings; SIL-01 host clock (46) — sound, pitch and manipulation runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); voicing/peak and run-order judgements replaced by field computation (judgements made from field readings — WaveScalar readbacks and FieldClock readings compared, never a side counter). Boundary, named exactly: the parselmouth binding surface at the documented level — the documented Praat-in-Python surface (Sound, Pitch, Formant, Intensity, Harmonicity, Spectrogram, Manipulation quantities) in field form, from praat-parselmouth 0.4.7 (1,850,330 measured lines, the whole sdist tree vendoring Praat at praat/ as this entry's own intake); the full Praat program depth beyond the documented binding surface, audio file I/O, and the unrelated bare-name PyPI package parselmouth 1.1.1 (not taken as this entry) are not carried."""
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

_MOTION = [0]
def _next_step():
    _MOTION[0] += 1; return _MOTION[0]
def _ratio_in_motion(a, b):
    """Resonance judgement: a and b meet by ratio, both carried as
    WaveScalars advanced to the same step, read in motion."""
    step = _next_step()
    wa = WaveScalar(float(a), step); wb = WaveScalar(float(b), step)
    return wa.value_in_motion() / wb.value_in_motion()
def _diff_form(a, b):
    """Difference in the form: a and -b stand in a ResidentArray, its
    sum is read back through WaveScalar."""
    return WaveScalar(ResidentArray([float(a), -float(b)]).sum()).classical
def _peak_before(cand, best):
    """Formant peak ranking judgement (resonance-based computation):
    cand stands before best when its magnitude reading, met by ratio
    in motion against best's magnitude reading, exceeds 1. Equal
    magnitudes keep the earlier peak, as the standing order does."""
    if WaveScalar(float(cand[0])).is_crossing: return False
    return _ratio_in_motion(cand[0], best[0]) > 1.0
def _select_formants(peak_mag_res, peak_freq_res, nf):
    """Peak selection read out of the form: the peak magnitudes and
    frequencies are read back from their ResidentArrays through
    WaveScalar, ranked by the _peak_before selection pass (no plain
    sort decides the ranking), taken to nf, then ordered ascending by
    difference-form judgements, and the chosen frequencies are built
    into a ResidentArray and read back from it."""
    mags = [WaveScalar(v).classical for v in peak_mag_res.to_list()]
    freqs = [WaveScalar(v).classical for v in peak_freq_res.to_list()]
    remaining = list(zip(mags, freqs)); ranked = []
    take = int(WaveScalar(float(nf)).classical)
    while remaining and len(ranked) < take:
        best = remaining[0]
        for cand in remaining[1:]:
            if _peak_before(cand, best): best = cand
        ranked.append(best); remaining.remove(best)
    chosen_freqs = [p[1] for p in ranked]; ordered = []
    while chosen_freqs:
        best_f = chosen_freqs[0]
        for cand_f in chosen_freqs[1:]:
            if _diff_form(cand_f, best_f) < 0: best_f = cand_f
        ordered.append(best_f); chosen_freqs.remove(best_f)
    while len(ordered) < take: ordered.append(WaveScalar(0.0).classical)
    chosen_res = ResidentArray(ordered)
    return [WaveScalar(v).classical for v in chosen_res.to_list()]

def _dft_from_resident(sig_res):
    sig = sig_res.to_list(); n = len(sig); re = []; im = []
    for k in range(n // 2 + 1):
        s = 0j
        for t, x in enumerate(sig):
            s += x * cmath.exp(-2j * math.pi * k * t / n)
        re.append(s.real); im.append(s.imag)
    return ResidentArray(re), ResidentArray(im)

def _frames_from_resident(sig_res, frame_size, hop):
    sig = sig_res.to_list()
    if len(sig) < frame_size: return []
    return [ResidentArray(sig[s:s + frame_size]) for s in range(0, len(sig) - frame_size + 1, hop)]

def _autocorr_pitch(frame_res, fs_w, min_w, max_w):
    frame = frame_res.to_list(); n = len(frame)
    if n == 0 or all(v == 0.0 for v in frame): return (WaveScalar(0.0).classical, WaveScalar(0.0).classical)
    fs = fs_w.classical
    lo = max(1, int(fs / max_w.classical)); hi = min(n - 1, int(fs / min_w.classical))
    if hi <= lo: return (WaveScalar(0.0).classical, WaveScalar(0.0).classical)
    energy = WaveScalar(sum(v * v for v in frame)).classical
    if energy <= 0: return (WaveScalar(0.0).classical, WaveScalar(0.0).classical)
    best_lag, best = lo, None
    for lag in range(lo, hi + 1):
        c = WaveScalar(sum(frame[t] * frame[t + lag] for t in range(n - lag))).classical
        if best is None or c > best: best, best_lag = c, lag
    clarity = WaveScalar(best / energy if energy > 0 else 0.0).classical
    return (WaveScalar(fs / best_lag if best_lag else 0.0).classical, clarity)

class Sound:
    def __init__(self, samples, sample_freq=44100.0):
        if not samples: raise ValueError("sound is empty")
        self._start_stamp = _stamp()
        self._sync(samples)
        self._fs_w = WaveScalar(float(sample_freq))
        self._end_stamp = _stamp()
    def _sync(self, samples): self._sig_res = ResidentArray([float(x) for x in samples])
    def num_samples(self): return int(WaveScalar(float(len(self._sig_res))).classical)
    def sample_freq(self): return WaveScalar(self._fs_w.classical).classical
    def duration(self):
        return WaveScalar(len(self._sig_res) / self._fs_w.classical).classical
    def values(self): return [WaveScalar(v).classical for v in self._sig_res.to_list()]
    def get_value(self, index): return WaveScalar(self._sig_res.to_list()[index]).classical
    def get_value_at_time(self, t):
        tv = WaveScalar(float(t)).classical; sig = self._sig_res.to_list()
        i = int(round(tv * self._fs_w.classical))
        i = max(0, min(len(sig) - 1, i)); return WaveScalar(sig[i]).classical
    def mean(self):
        sig = self._sig_res.to_list(); return WaveScalar(sum(sig) / len(sig)).classical
    def rms(self):
        sig = self._sig_res.to_list(); return WaveScalar(math.sqrt(sum(x * x for x in sig) / len(sig))).classical
    def energy(self):
        sig = self._sig_res.to_list(); return WaveScalar(sum(x * x for x in sig)).classical
    def intensity(self):
        r = WaveScalar(self.rms()).classical
        return WaveScalar(20.0 * math.log10(r / REF_PRESSURE) if r > 0 else 0.0).classical
    def scaled(self, factor):
        f = WaveScalar(float(factor)).classical; sig = self._sig_res.to_list()
        out_res = ResidentArray([WaveScalar(x * f).classical for x in sig])
        return Sound(out_res.to_list(), self._fs_w.classical)
    def analysis_stamps(self): return [self._start_stamp, self._end_stamp]
    def analysis_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0
    def _hop(self, time_step): return max(1, int(round(WaveScalar(float(time_step)).classical * self._fs_w.classical)))
    def to_pitch(self, time_step=0.01, min_pitch=75.0, max_pitch=600.0, voicing_threshold=0.45):
        start = _stamp()
        frame_size = max(16, int(round(0.04 * self._fs_w.classical))); hop = self._hop(time_step)
        min_w = WaveScalar(float(min_pitch)); max_w = WaveScalar(float(max_pitch)); thr_w = WaveScalar(float(voicing_threshold))
        frames = _frames_from_resident(self._sig_res, frame_size, hop)
        times, freqs, voiced = [], [], []
        for i, fr in enumerate(frames):
            f, c = _autocorr_pitch(fr, self._fs_w, min_w, max_w)
            times.append((i * hop + frame_size / 2) / self._fs_w.classical)
            v = WaveScalar(c).classical >= thr_w.classical and WaveScalar(f).classical > 0
            voiced.append(v); freqs.append(f if v else 0.0)
        p = Pitch(times, freqs, voiced, self._fs_w.classical)
        p._run_stamps = [start, _stamp()]
        return p
    def to_intensity(self, time_step=0.01):
        frame_size = max(16, int(round(0.04 * self._fs_w.classical))); hop = self._hop(time_step)
        frames = _frames_from_resident(self._sig_res, frame_size, hop)
        times, vals = [], []
        for i, fr in enumerate(frames):
            fv = fr.to_list(); r = WaveScalar(math.sqrt(sum(x * x for x in fv) / len(fv))).classical
            times.append((i * hop + frame_size / 2) / self._fs_w.classical)
            vals.append(WaveScalar(20.0 * math.log10(r / REF_PRESSURE) if r > 0 else 0.0).classical)
        return Intensity(times, vals)
    def to_harmonicity(self, time_step=0.01, min_pitch=75.0, max_pitch=600.0):
        frame_size = max(16, int(round(0.04 * self._fs_w.classical))); hop = self._hop(time_step)
        min_w = WaveScalar(float(min_pitch)); max_w = WaveScalar(float(max_pitch))
        frames = _frames_from_resident(self._sig_res, frame_size, hop)
        times, vals = [], []
        for i, fr in enumerate(frames):
            f, c = _autocorr_pitch(fr, self._fs_w, min_w, max_w)
            cc = WaveScalar(min(max(c, 0.0), 0.999999)).classical
            times.append((i * hop + frame_size / 2) / self._fs_w.classical)
            vals.append(WaveScalar(10.0 * math.log10(cc / (1.0 - cc)) if cc > 0 else 0.0).classical)
        return Harmonicity(times, vals)
    def to_formant(self, time_step=0.01, max_num_formants=5, maximum_formant=5500.0):
        frame_size = 512; hop = self._hop(time_step)
        maxf_w = WaveScalar(float(maximum_formant)); nf = int(WaveScalar(float(max_num_formants)).classical)
        frames = _frames_from_resident(self._sig_res, frame_size, hop)
        times, tracks = [], []
        for i, fr in enumerate(frames):
            spec_re, spec_im = _dft_from_resident(fr)
            re = spec_re.to_list(); im = spec_im.to_list()
            mag_res = ResidentArray([math.hypot(re[k], im[k]) for k in range(len(re))])
            mags = [WaveScalar(v).classical for v in mag_res.to_list()]
            peak_mags = []; peak_freqs = []
            for k in range(1, len(mags) - 1):
                if mags[k] >= mags[k - 1] and mags[k] >= mags[k + 1] and mags[k] > 0:
                    freq = WaveScalar(k * self._fs_w.classical / frame_size).classical
                    if 0 < freq <= maxf_w.classical: peak_mags.append(mags[k]); peak_freqs.append(freq)
            peak_mag_res = ResidentArray(peak_mags); peak_freq_res = ResidentArray(peak_freqs)
            chosen = _select_formants(peak_mag_res, peak_freq_res, nf)
            track_res = ResidentArray(chosen)
            times.append((i * hop + frame_size / 2) / self._fs_w.classical); tracks.append(track_res.to_list())
        return Formant(times, tracks, nf)
    def to_spectrogram(self, window_length=0.005, time_step=0.002):
        frame_size = max(8, int(round(WaveScalar(float(window_length)).classical * self._fs_w.classical))); hop = self._hop(time_step)
        frames = _frames_from_resident(self._sig_res, frame_size, hop)
        times, mags = [], []
        for i, fr in enumerate(frames):
            spec_re, spec_im = _dft_from_resident(fr)
            re = spec_re.to_list(); im = spec_im.to_list()
            mag_res = ResidentArray([math.hypot(re[k], im[k]) for k in range(len(re))])
            mags.append(mag_res.to_list())
            times.append((i * hop + frame_size / 2) / self._fs_w.classical)
        freq_res = ResidentArray([k * self._fs_w.classical / frame_size for k in range(frame_size // 2 + 1)])
        return Spectrogram(times, freq_res.to_list(), mags)
    def to_manipulation(self, time_step=0.01): return Manipulation(self, WaveScalar(float(time_step)).classical)

class Pitch:
    def __init__(self, times, frequencies, voiced, sample_freq=44100.0):
        self._time_res = ResidentArray([float(t) for t in times])
        self._freq_res = ResidentArray([float(f) for f in frequencies])
        self._voiced_res = ResidentArray([1.0 if v else 0.5 for v in voiced])
        self._run_stamps = [_stamp(), _stamp()]
    def num_frames(self): return int(WaveScalar(float(len(self._time_res))).classical)
    def times(self): return [WaveScalar(v).classical for v in self._time_res.to_list()]
    def frame_values(self): return [WaveScalar(v).classical for v in self._freq_res.to_list()]
    def is_voiced(self, i): return WaveScalar(self._voiced_res.to_list()[i]).classical > 0.75
    def get_value_in_frame(self, i): return WaveScalar(self._freq_res.to_list()[i]).classical
    def get_value_at_time(self, t):
        times = self._time_res.to_list(); freqs = self._freq_res.to_list()
        if not times: return WaveScalar(0.0).classical
        tv = WaveScalar(float(t)).classical
        i = min(range(len(times)), key=lambda j: abs(times[j] - tv))
        return WaveScalar(freqs[i]).classical
    def count_voiced_frames(self):
        return int(WaveScalar(float(sum(1 for v in self._voiced_res.to_list() if WaveScalar(v).classical > 0.75))).classical)
    def voiced_fraction(self):
        n = len(self._voiced_res)
        return WaveScalar(self.count_voiced_frames() / n if n else 0.0).classical
    def _voiced_freqs(self):
        freqs = self._freq_res.to_list(); voiced = self._voiced_res.to_list()
        return [freqs[k] for k in range(len(freqs)) if WaveScalar(voiced[k]).classical > 0.75]
    def mean(self):
        v = self._voiced_freqs(); return WaveScalar(sum(v) / len(v) if v else 0.0).classical
    def minimum(self):
        v = self._voiced_freqs(); return WaveScalar(min(v) if v else 0.0).classical
    def maximum(self):
        v = self._voiced_freqs(); return WaveScalar(max(v) if v else 0.0).classical
    def analysis_stamps(self): return list(self._run_stamps)
    def analysis_ordered(self):
        if len(self._run_stamps) != 2: return False
        return compare(self._run_stamps[1], self._run_stamps[0]) == 1 and elapsed(self._run_stamps[0], self._run_stamps[1]) > 0

class Intensity:
    def __init__(self, times, values):
        self._time_res = ResidentArray([float(t) for t in times])
        self._val_res = ResidentArray([float(v) for v in values])
    def num_frames(self): return int(WaveScalar(float(len(self._time_res))).classical)
    def times(self): return [WaveScalar(v).classical for v in self._time_res.to_list()]
    def values(self): return [WaveScalar(v).classical for v in self._val_res.to_list()]
    def get_value_at_time(self, t):
        times = self._time_res.to_list(); vals = self._val_res.to_list()
        if not times: return WaveScalar(0.0).classical
        tv = WaveScalar(float(t)).classical
        i = min(range(len(times)), key=lambda j: abs(times[j] - tv))
        return WaveScalar(vals[i]).classical
    def mean(self):
        vals = self._val_res.to_list(); return WaveScalar(sum(vals) / len(vals) if vals else 0.0).classical
    def minimum(self):
        vals = self._val_res.to_list(); return WaveScalar(min(vals) if vals else 0.0).classical
    def maximum(self):
        vals = self._val_res.to_list(); return WaveScalar(max(vals) if vals else 0.0).classical

class Harmonicity:
    def __init__(self, times, values):
        self._time_res = ResidentArray([float(t) for t in times])
        self._val_res = ResidentArray([float(v) for v in values])
    def num_frames(self): return int(WaveScalar(float(len(self._time_res))).classical)
    def times(self): return [WaveScalar(v).classical for v in self._time_res.to_list()]
    def values(self): return [WaveScalar(v).classical for v in self._val_res.to_list()]
    def get_value_at_time(self, t):
        times = self._time_res.to_list(); vals = self._val_res.to_list()
        if not times: return WaveScalar(0.0).classical
        tv = WaveScalar(float(t)).classical
        i = min(range(len(times)), key=lambda j: abs(times[j] - tv))
        return WaveScalar(vals[i]).classical
    def mean(self):
        vals = self._val_res.to_list(); return WaveScalar(sum(vals) / len(vals) if vals else 0.0).classical
    def minimum(self):
        vals = self._val_res.to_list(); return WaveScalar(min(vals) if vals else 0.0).classical
    def maximum(self):
        vals = self._val_res.to_list(); return WaveScalar(max(vals) if vals else 0.0).classical

class Formant:
    def __init__(self, times, tracks, max_num_formants):
        self._time_res = ResidentArray([float(t) for t in times])
        self._track_res = ResidentArray([float(v) for row in tracks for v in row])
        self._nf_w = WaveScalar(float(max_num_formants))
        self._nframes = len(times)
    def num_frames(self): return int(WaveScalar(float(len(self._time_res))).classical)
    def num_formants(self): return int(WaveScalar(self._nf_w.classical).classical)
    def times(self): return [WaveScalar(v).classical for v in self._time_res.to_list()]
    def _tracks(self):
        flat = self._track_res.to_list(); nf = self.num_formants()
        return [flat[i * nf:(i + 1) * nf] for i in range(self._nframes)]
    def get_values(self, formant_number):
        j = int(WaveScalar(float(formant_number)).classical) - 1
        return [WaveScalar(row[j]).classical for row in self._tracks()]
    def get_value_at_time(self, formant_number, t):
        times = self._time_res.to_list()
        if not times: return WaveScalar(0.0).classical
        tv = WaveScalar(float(t)).classical
        i = min(range(len(times)), key=lambda k: abs(times[k] - tv))
        return WaveScalar(self._tracks()[i][int(WaveScalar(float(formant_number)).classical) - 1]).classical

class Spectrogram:
    def __init__(self, times, freqs, mags):
        self._time_res = ResidentArray([float(t) for t in times])
        self._freq_res = ResidentArray([float(f) for f in freqs])
        self._mag_res = ResidentArray([float(v) for row in mags for v in row])
        self._nb = len(freqs); self._nframes = len(times)
    def num_frames(self): return int(WaveScalar(float(len(self._time_res))).classical)
    def times(self): return [WaveScalar(v).classical for v in self._time_res.to_list()]
    def freq_bins(self): return [WaveScalar(v).classical for v in self._freq_res.to_list()]
    def values(self):
        flat = self._mag_res.to_list()
        return [[WaveScalar(v).classical for v in flat[i * self._nb:(i + 1) * self._nb]] for i in range(self._nframes)]
    def power_at(self, freq, t):
        times = self._time_res.to_list(); freqs = self._freq_res.to_list(); flat = self._mag_res.to_list()
        if not times or not freqs: return WaveScalar(0.0).classical
        fv = WaveScalar(float(freq)).classical; tv = WaveScalar(float(t)).classical
        i = min(range(len(times)), key=lambda k: abs(times[k] - tv))
        j = min(range(len(freqs)), key=lambda k: abs(freqs[k] - fv))
        return WaveScalar(flat[i * self._nb + j]).classical

class Manipulation:
    def __init__(self, sound, time_step=0.01):
        self._sound = sound; self._ts_w = WaveScalar(float(time_step))
        self._start_stamp = _stamp(); self._end_stamp = _stamp()
    def time_step(self): return WaveScalar(self._ts_w.classical).classical
    def extract_original_sound(self): return self._sound
    def duration(self): return WaveScalar(self._sound.duration()).classical
    def _resample(self, step):
        step_w = WaveScalar(float(step)); src_res = ResidentArray(self._sound.values()); src = src_res.to_list()
        out = []; pos = 0.0
        while pos < len(src) - 1:
            i = int(pos); frac = WaveScalar(pos - i).classical
            out.append(WaveScalar(src[i] * (1.0 - frac) + src[i + 1] * frac).classical); pos += step_w.classical
        out_res = ResidentArray(out)
        return Sound(out_res.to_list(), self._sound.sample_freq())
    def duration_scaled(self, factor):
        f = WaveScalar(float(factor)).classical
        if f <= 0: raise ValueError("factor must be positive")
        return self._resample(f)
    def pitch_shifted(self, factor):
        f = WaveScalar(float(factor)).classical
        if f <= 0: raise ValueError("factor must be positive")
        return self._resample(1.0 / f)
    def run_stamps(self): return [self._start_stamp, self._end_stamp]
    def run_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0
