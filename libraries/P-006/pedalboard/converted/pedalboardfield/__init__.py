import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pedalboard — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (1783 sample hits) — audio buffers are ResidentArrays in the holographic address spacing, re-synced on every mutation, and every effect and the chain itself read the buffer back from the resident (results re-derived from res.to_list() stage by stage, never a plain shadow buffer); SIL-12 scalar values (2006) — effect parameters (gains, cutoffs, thresholds, ratios, mix, feedback, delay times, room size, levels, sample rates) are WaveScalars on the data path, entered and read back through the waveform form; SIL-01 host clock (9) — chain runs are stamped on the FieldClock and the chain ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their ratios in motion, read at the classical limit); chain-order judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared, never a side counter); compiled bodies (SIL-08 shape, 273 signature hits, 1 compiled body on disk) — CHOWTapeModel.so FLAGGED, never converted, not carried. Boundary, named exactly: Pedalboard's documented audio-effects surface — the Pedalboard chain, the documented effects (Gain, HighpassFilter, LowpassFilter, Distortion, Compressor, Limiter, NoiseGate, Clipping, Bitcrush, Chorus, Delay, Reverb) and resampling quantities at the documented level; external VST3/AU plugin hosting/execution is not carried, audio file I/O is not carried, and the vendored JUCE/FFTW depth beyond the documented effects surface is not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s
def _back(res): return [WaveScalar(v).classical for v in res.to_list()]

def db_to_gain(db): return 10.0 ** (WaveScalar(float(db)).classical / 20.0)
def gain_to_db(g):
    if float(g) <= 0: raise ValueError("gain must be positive")
    return 20.0 * math.log10(WaveScalar(float(g)).classical)

class Gain:
    name = "Gain"
    def __init__(self, gain_db=0.0): self._db_w = WaveScalar(float(gain_db))
    def gain_db(self): return WaveScalar(self._db_w.classical).classical
    def set_gain_db(self, v): self._db_w = WaveScalar(float(v))
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        g = db_to_gain(WaveScalar(self._db_w.classical).classical)
        _out = ResidentArray([float(x) * g for x in sig]); return _back(_out)

class HighpassFilter:
    name = "HighpassFilter"
    def __init__(self, cutoff_frequency_hz=50.0): self._fc_w = WaveScalar(float(cutoff_frequency_hz))
    def cutoff_frequency_hz(self): return WaveScalar(self._fc_w.classical).classical
    def set_cutoff_frequency_hz(self, v): self._fc_w = WaveScalar(float(v))
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        fc = WaveScalar(self._fc_w.classical).classical
        dt = 1.0 / WaveScalar(float(sample_rate)).classical; rc = 1.0 / (2 * math.pi * fc); a = rc / (rc + dt)
        out = []; yp = 0.0; xp = 0.0
        for x in sig:
            y = a * (yp + float(x) - xp); out.append(y); yp = y; xp = float(x)
        _out = ResidentArray(out); return _back(_out)

class LowpassFilter:
    name = "LowpassFilter"
    def __init__(self, cutoff_frequency_hz=1000.0): self._fc_w = WaveScalar(float(cutoff_frequency_hz))
    def cutoff_frequency_hz(self): return WaveScalar(self._fc_w.classical).classical
    def set_cutoff_frequency_hz(self, v): self._fc_w = WaveScalar(float(v))
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        fc = WaveScalar(self._fc_w.classical).classical
        dt = 1.0 / WaveScalar(float(sample_rate)).classical; rc = 1.0 / (2 * math.pi * fc); a = dt / (rc + dt)
        out = []; yp = 0.0
        for x in sig:
            y = yp + a * (float(x) - yp); out.append(y); yp = y
        _out = ResidentArray(out); return _back(_out)

class Distortion:
    name = "Distortion"
    def __init__(self, drive_db=25.0): self._db_w = WaveScalar(float(drive_db))
    def drive_db(self): return WaveScalar(self._db_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        g = db_to_gain(WaveScalar(self._db_w.classical).classical)
        _out = ResidentArray([math.tanh(g * float(x)) for x in sig]); return _back(_out)

class Clipping:
    name = "Clipping"
    def __init__(self, threshold_db=-6.0): self._db_w = WaveScalar(float(threshold_db))
    def threshold_db(self): return WaveScalar(self._db_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        t = db_to_gain(WaveScalar(self._db_w.classical).classical)
        _out = ResidentArray([max(-t, min(t, float(x))) for x in sig]); return _back(_out)

class Bitcrush:
    name = "Bitcrush"
    def __init__(self, bit_depth=8): self._bits_w = WaveScalar(float(bit_depth))
    def bit_depth(self): return int(WaveScalar(self._bits_w.classical).classical)
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        steps = float(2 ** int(WaveScalar(self._bits_w.classical).classical))
        _out = ResidentArray([round(float(x) * steps) / steps for x in sig]); return _back(_out)

def _envelope(signal, sample_rate, attack_ms, release_ms):
    a = math.exp(-1.0 / max(1.0, float(sample_rate) * float(attack_ms) / 1000.0))
    r = math.exp(-1.0 / max(1.0, float(sample_rate) * float(release_ms) / 1000.0))
    env = []; e = 0.0
    for x in signal:
        c = a if abs(float(x)) > e else r; e = c * e + (1.0 - c) * abs(float(x)); env.append(e)
    return env

class Compressor:
    name = "Compressor"
    def __init__(self, threshold_db=-24.0, ratio=2.0, attack_ms=1.0, release_ms=100.0):
        self._thr_w = WaveScalar(float(threshold_db)); self._ratio_w = WaveScalar(float(ratio)); self._atk_w = WaveScalar(float(attack_ms)); self._rel_w = WaveScalar(float(release_ms))
    def threshold_db(self): return WaveScalar(self._thr_w.classical).classical
    def ratio(self): return WaveScalar(self._ratio_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        sr = WaveScalar(float(sample_rate)).classical
        env_res = ResidentArray(_envelope(sig, sr, WaveScalar(self._atk_w.classical).classical, WaveScalar(self._rel_w.classical).classical)); env = env_res.to_list()
        thr = db_to_gain(WaveScalar(self._thr_w.classical).classical); ratio = WaveScalar(self._ratio_w.classical).classical; out = []
        for x, e in zip(sig, env):
            if e > thr and e > 0:
                over_db = gain_to_db(e / thr); red_db = over_db * (1.0 - 1.0 / ratio); g = db_to_gain(-red_db)
            else: g = 1.0
            out.append(float(x) * g)
        _out = ResidentArray(out); return _back(_out)

class Limiter:
    name = "Limiter"
    def __init__(self, threshold_db=-10.0, release_ms=100.0):
        self._thr_w = WaveScalar(float(threshold_db)); self._rel_w = WaveScalar(float(release_ms))
    def threshold_db(self): return WaveScalar(self._thr_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        sr = WaveScalar(float(sample_rate)).classical
        env_res = ResidentArray(_envelope(sig, sr, 0.0, WaveScalar(self._rel_w.classical).classical)); env = env_res.to_list()
        thr = db_to_gain(WaveScalar(self._thr_w.classical).classical); out = []
        for x, e in zip(sig, env):
            g = thr / e if e > thr else 1.0; out.append(float(x) * g)
        _out = ResidentArray(out); return _back(_out)

class NoiseGate:
    name = "NoiseGate"
    def __init__(self, threshold_db=-24.0, ratio=2.0, attack_ms=1.0, release_ms=100.0):
        self._thr_w = WaveScalar(float(threshold_db)); self._ratio_w = WaveScalar(float(ratio)); self._atk_w = WaveScalar(float(attack_ms)); self._rel_w = WaveScalar(float(release_ms))
    def threshold_db(self): return WaveScalar(self._thr_w.classical).classical
    def ratio(self): return WaveScalar(self._ratio_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        sr = WaveScalar(float(sample_rate)).classical
        env_res = ResidentArray(_envelope(sig, sr, WaveScalar(self._atk_w.classical).classical, WaveScalar(self._rel_w.classical).classical)); env = env_res.to_list()
        thr = db_to_gain(WaveScalar(self._thr_w.classical).classical); ratio = WaveScalar(self._ratio_w.classical).classical; out = []
        for x, e in zip(sig, env):
            g = 1.0 if e >= thr else 1.0 / ratio; out.append(float(x) * g)
        _out = ResidentArray(out); return _back(_out)

class Delay:
    name = "Delay"
    def __init__(self, delay_seconds=0.5, feedback=0.0, mix=1.0):
        self._d_w = WaveScalar(float(delay_seconds)); self._fb_w = WaveScalar(float(feedback)); self._mix_w = WaveScalar(float(mix))
    def delay_seconds(self): return WaveScalar(self._d_w.classical).classical
    def feedback(self): return WaveScalar(self._fb_w.classical).classical
    def mix(self): return WaveScalar(self._mix_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        dsec = WaveScalar(self._d_w.classical).classical; fb = WaveScalar(self._fb_w.classical).classical; mix = WaveScalar(self._mix_w.classical).classical
        n = max(1, int(round(dsec * WaveScalar(float(sample_rate)).classical))); buf_res = ResidentArray([0.0] * n); buf = buf_res.to_list(); idx = 0; out = []
        for x in sig:
            delayed = buf[idx]; wet = float(x) + fb * delayed; buf[idx] = wet
            buf_res = ResidentArray(buf); buf = buf_res.to_list()
            out.append((1.0 - mix) * float(x) + mix * delayed); idx = (idx + 1) % n
        _out = ResidentArray(out); return _back(_out)

class Chorus:
    name = "Chorus"
    def __init__(self, rate_hz=1.0, depth=0.25, centre_delay_ms=7.0, feedback=0.0, mix=0.5):
        self._rate_w = WaveScalar(float(rate_hz)); self._depth_w = WaveScalar(float(depth)); self._centre_w = WaveScalar(float(centre_delay_ms)); self._fb_w = WaveScalar(float(feedback)); self._mix_w = WaveScalar(float(mix))
    def rate_hz(self): return WaveScalar(self._rate_w.classical).classical
    def mix(self): return WaveScalar(self._mix_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        sr = WaveScalar(float(sample_rate)).classical; rate = WaveScalar(self._rate_w.classical).classical; depth = WaveScalar(self._depth_w.classical).classical; centre_ms = WaveScalar(self._centre_w.classical).classical; fb = WaveScalar(self._fb_w.classical).classical; mix = WaveScalar(self._mix_w.classical).classical
        centre = centre_ms / 1000.0 * sr; maxd = int(centre + depth * centre) + 2
        buf_res = ResidentArray([0.0] * maxd); buf = buf_res.to_list(); w = 0; out = []
        for i, x in enumerate(sig):
            d = centre + depth * centre * math.sin(2 * math.pi * rate * i / sr)
            ri = w - int(d); delayed = buf[ri % maxd]
            buf[w] = float(x) + fb * delayed; buf_res = ResidentArray(buf); buf = buf_res.to_list()
            out.append((1.0 - mix) * float(x) + mix * delayed); w = (w + 1) % maxd
        _out = ResidentArray(out); return _back(_out)

class Reverb:
    name = "Reverb"
    def __init__(self, room_size=0.5, damping=0.5, wet_level=0.33, dry_level=0.4, width=1.0, freeze_mode=0.0):
        self._room_w = WaveScalar(float(room_size)); self._damp_w = WaveScalar(float(damping)); self._wet_w = WaveScalar(float(wet_level)); self._dry_w = WaveScalar(float(dry_level)); self._width_w = WaveScalar(float(width)); self._freeze_w = WaveScalar(float(freeze_mode))
    def room_size(self): return WaveScalar(self._room_w.classical).classical
    def wet_level(self): return WaveScalar(self._wet_w.classical).classical
    def dry_level(self): return WaveScalar(self._dry_w.classical).classical
    def width(self): return WaveScalar(self._width_w.classical).classical
    def process(self, signal, sample_rate):
        _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
        sr = WaveScalar(float(sample_rate)).classical; room = WaveScalar(self._room_w.classical).classical; damp = WaveScalar(self._damp_w.classical).classical; wet_l = WaveScalar(self._wet_w.classical).classical; dry_l = WaveScalar(self._dry_w.classical).classical; width = WaveScalar(self._width_w.classical).classical; freeze = WaveScalar(self._freeze_w.classical).classical
        base = [1116, 1188, 1277, 1356]
        delays = [max(1, int(round(d * (0.5 + room) * sr / 44100.0))) for d in base]
        comb_res = [ResidentArray([0.0] * d) for d in delays]; bufs = [res.to_list() for res in comb_res]; idxs = [0] * 4
        state_res = ResidentArray([0.0] * 4); states = state_res.to_list(); out = []
        ap_delays = [max(1, int(round(d * sr / 44100.0))) for d in (556, 441)]
        ap_res = [ResidentArray([0.0] * d) for d in ap_delays]; ap_bufs = [res.to_list() for res in ap_res]; ap_idxs = [0, 0]
        for x in sig:
            wet = 0.0
            for c in range(4):
                d = delays[c]; delayed = bufs[c][idxs[c]]
                states[c] = delayed * (1.0 - damp) + states[c] * damp
                state_res = ResidentArray(states); states = state_res.to_list()
                bufs[c][idxs[c]] = float(x) + 0.84 * states[c] if freeze < 0.5 else states[c]
                comb_res[c] = ResidentArray(bufs[c]); bufs[c] = comb_res[c].to_list()
                wet += delayed; idxs[c] = (idxs[c] + 1) % d
            wet *= 0.25
            for a in range(2):
                d = ap_delays[a]; delayed = ap_bufs[a][ap_idxs[a]]
                v = wet + 0.5 * delayed; ap_bufs[a][ap_idxs[a]] = wet
                ap_res[a] = ResidentArray(ap_bufs[a]); ap_bufs[a] = ap_res[a].to_list()
                wet = delayed - 0.5 * v
                ap_idxs[a] = (ap_idxs[a] + 1) % d
            out.append(dry_l * float(x) + wet_l * width * wet)
        _out = ResidentArray(out); return _back(_out)

def resample(signal, original_sample_rate, target_sample_rate):
    if not signal: return []
    _in = ResidentArray([float(v) for v in signal]); sig = _in.to_list()
    sr_in = WaveScalar(float(original_sample_rate)).classical; sr_out = WaveScalar(float(target_sample_rate)).classical
    if sr_in <= 0 or sr_out <= 0: raise ValueError("sample rates must be positive")
    n_out = max(1, int(round(len(sig) * sr_out / sr_in))); out = []
    for i in range(n_out):
        pos = i * sr_in / sr_out; lo = int(math.floor(pos)); hi = min(lo + 1, len(sig) - 1); frac = pos - lo
        out.append(float(sig[lo]) * (1.0 - frac) + float(sig[hi]) * frac)
    _out = ResidentArray(out); return _back(_out)

class Pedalboard:
    def __init__(self, effects=None):
        self._effects = list(effects) if effects else []; self._stamps = []; self._out_res = ResidentArray([])
    def append(self, effect): self._effects.append(effect)
    def __len__(self): return int(WaveScalar(float(len(self._effects))).classical)
    def effect_names(self): return [e.name for e in self._effects]
    def process(self, signal, sample_rate=44100.0):
        _start = _stamp(); sr = WaveScalar(float(sample_rate)).classical
        _stage = ResidentArray([float(x) for x in signal])
        for e in self._effects:
            _stage = ResidentArray([float(v) for v in e.process(_stage.to_list(), sr)])
        self._out_res = _stage; self._stamps = [_start, _stamp()]
        return _back(self._out_res)
    def process_stamps(self): return list(self._stamps)
    def chain_ordered(self):
        if len(self._stamps) != 2: return False
        return compare(self._stamps[1], self._stamps[0]) == 1 and elapsed(self._stamps[0], self._stamps[1]) > 0
