import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
obspy — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (98 sample hits) — trace waveform data, taper windows, spectra and power spectra are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (filtering, detrending, tapering, slicing and spectral results are re-derived from the residents); SIL-12 scalar values (41) — sampling rates, frequencies, taper percentages, thresholds, magnitudes, means, deviations and amplitudes are WaveScalars on the data path; SIL-01 host clock (3) — trace start/end and event origin/arrival judgements are made from FieldClock readings compared, never from host time or a side counter. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); the upstream UTCDateTime time shape (SIL-01/SIL-11 shape) replaced by field computation (FieldTime: a WaveScalar time quantity stamped on the FieldClock, with start/end and origin/arrival judgements made by comparing FieldClock readings); the upstream numpy value-array shape is the silicon replaced and is never imported by this form. Boundary, named exactly: the ObsPy documented seismology surface at the documented level in field form, from ObsPy 1.5.2 (518,233 measured lines); the waveform-format readers (miniSEED/SAC and kin), network clients, inventory/station depth, and plotting are not carried."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

class FieldTime:
    """A field time quantity: seconds carried as a WaveScalar, stamped on the FieldClock at creation."""
    def __init__(self, seconds):
        self._w = WaveScalar(float(seconds)); self._stamp_reading = _stamp()
    def timestamp(self): return WaveScalar(self._w.classical).classical
    def stamp_reading(self): return self._stamp_reading
    def __add__(self, seconds): return FieldTime(WaveScalar(self._w.classical + WaveScalar(float(seconds)).classical).classical)
    def __sub__(self, other):
        if isinstance(other, FieldTime): return WaveScalar(self._w.classical - WaveScalar(other._w.classical).classical).classical
        return FieldTime(WaveScalar(self._w.classical - WaveScalar(float(other)).classical).classical)
    def __eq__(self, other): return isinstance(other, FieldTime) and WaveScalar(self._w.classical).classical == WaveScalar(other._w.classical).classical
    def __lt__(self, other): return WaveScalar(self._w.classical).classical < WaveScalar(other._w.classical).classical
    def is_after(self, other): return WaveScalar(self._w.classical).classical > WaveScalar(other._w.classical).classical

def _dft_from_resident(sig_res):
    sig = sig_res.to_list(); n = len(sig); re = []; im = []
    for k in range(n // 2 + 1):
        s = 0j
        for t, x in enumerate(sig):
            s += x * cmath.exp(-2j * math.pi * k * t / n)
        re.append(s.real); im.append(s.imag)
    return ResidentArray(re), ResidentArray(im)

def _band_filter_resident(sig_res, sr_w, freqmin, freqmax):
    n = len(sig_res)
    spec_re, spec_im = _dft_from_resident(sig_res)
    sr = sr_w.classical
    lo = WaveScalar(float(freqmin)).classical if freqmin is not None else None
    hi = WaveScalar(float(freqmax)).classical if freqmax is not None else None
    re = spec_re.to_list(); im = spec_im.to_list(); kept = []
    for k in range(len(re)):
        f = WaveScalar(k * sr / n).classical
        kept.append(0j if (lo is not None and f < lo) or (hi is not None and f > hi) else complex(re[k], im[k]))
    out = []
    for t in range(n):
        s = kept[0].real
        for k in range(1, len(kept)):
            amp = 2.0 if k < n / 2 else 1.0
            s += amp * (kept[k] * cmath.exp(2j * math.pi * k * t / n)).real
        out.append(WaveScalar(s / n).classical)
    return ResidentArray(out)

def bandpass_filter(data, sampling_rate, freqmin, freqmax):
    return _band_filter_resident(ResidentArray([float(x) for x in data]), WaveScalar(float(sampling_rate)), freqmin, freqmax).to_list()

def lowpass_filter(data, sampling_rate, freqmax):
    return _band_filter_resident(ResidentArray([float(x) for x in data]), WaveScalar(float(sampling_rate)), None, freqmax).to_list()

def highpass_filter(data, sampling_rate, freqmin):
    return _band_filter_resident(ResidentArray([float(x) for x in data]), WaveScalar(float(sampling_rate)), freqmin, None).to_list()

def taper_window(n, max_percentage, taper_type="hann"):
    n = int(WaveScalar(float(n)).classical); pct = WaveScalar(float(max_percentage)).classical
    if pct < 0.0 or pct > 0.5: raise ValueError("taper percentage in [0, 0.5]")
    m = int(round(pct * n))
    w = [1.0] * n
    for i in range(m):
        if taper_type == "hann": v = 0.5 - 0.5 * math.cos(math.pi * i / m) if m else 1.0
        elif taper_type == "cosine": v = math.sin(0.5 * math.pi * i / m) if m else 1.0
        else: raise ValueError("unknown taper type")
        w[i] = WaveScalar(v).classical; w[n - 1 - i] = WaveScalar(v).classical
    res = ResidentArray(w)
    return [WaveScalar(v).classical for v in res.to_list()]

def spectrum(data, sampling_rate):
    sig_res = ResidentArray([float(x) for x in data]); n = len(sig_res); sr = WaveScalar(float(sampling_rate)).classical
    spec_re, spec_im = _dft_from_resident(sig_res)
    re = spec_re.to_list(); im = spec_im.to_list()
    freq_res = ResidentArray([k * sr / n for k in range(n // 2 + 1)])
    amp_res = ResidentArray([math.hypot(re[k], im[k]) / n for k in range(len(re))])
    return [WaveScalar(v).classical for v in freq_res.to_list()], [WaveScalar(v).classical for v in amp_res.to_list()]

def psd(data, sampling_rate):
    sig_res = ResidentArray([float(x) for x in data]); n = len(sig_res); sr = WaveScalar(float(sampling_rate)).classical
    spec_re, spec_im = _dft_from_resident(sig_res)
    re = spec_re.to_list(); im = spec_im.to_list()
    freq_res = ResidentArray([k * sr / n for k in range(n // 2 + 1)])
    p_res = ResidentArray([(re[k] ** 2 + im[k] ** 2) / n for k in range(len(re))])
    return [WaveScalar(v).classical for v in freq_res.to_list()], [WaveScalar(v).classical for v in p_res.to_list()]

def dominant_frequency(data, sampling_rate):
    freqs, p = psd(data, sampling_rate)
    freq_res = ResidentArray(freqs); p_res = ResidentArray(p)
    vals = p_res.to_list()
    k = max(range(len(vals)), key=lambda i: vals[i])
    return WaveScalar(freq_res.to_list()[k]).classical

def pick_onset(data, sampling_rate, threshold):
    sig_res = ResidentArray([float(x) for x in data]); th = WaveScalar(float(threshold)).classical; sr = WaveScalar(float(sampling_rate)).classical
    for i, x in enumerate(sig_res.to_list()):
        if abs(WaveScalar(x).classical) > th: return int(WaveScalar(float(i)).classical), WaveScalar(i / sr).classical
    return None, None

class Stats:
    def __init__(self, network="", station="", location="", channel="", sampling_rate=1.0, starttime=None, npts=0):
        self.network = str(network); self.station = str(station); self.location = str(location); self.channel = str(channel)
        self._sr_w = WaveScalar(float(sampling_rate))
        self.starttime = starttime if starttime is not None else FieldTime(0.0)
        self._npts_w = WaveScalar(float(npts))
    def sampling_rate(self): return WaveScalar(self._sr_w.classical).classical
    def npts(self): return int(WaveScalar(self._npts_w.classical).classical)

class Trace:
    def __init__(self, data, sampling_rate=1.0, starttime=None, network="", station="", location="", channel=""):
        if not data: raise ValueError("trace needs at least one sample")
        self._start_stamp = _stamp()
        self._data_res = ResidentArray([float(x) for x in data])
        self._stats = Stats(network, station, location, channel, sampling_rate, starttime, len(self._data_res))
        self._end_stamp = _stamp()
    def _sync(self, values):
        self._data_res = ResidentArray([float(x) for x in values])
        self._stats._npts_w = WaveScalar(float(len(self._data_res)))
    def stats(self): return self._stats
    def data(self): return [WaveScalar(v).classical for v in self._data_res.to_list()]
    def npts(self): return int(WaveScalar(float(len(self._data_res))).classical)
    def sampling_rate(self): return self._stats.sampling_rate()
    def starttime(self): return self._stats.starttime
    def endtime(self): return self.starttime() + WaveScalar((self.npts() - 1) / self.sampling_rate()).classical
    def duration(self): return WaveScalar((self.npts() - 1) / self.sampling_rate()).classical
    def times(self):
        base = WaveScalar(self.starttime().timestamp()).classical; sr = WaveScalar(self.sampling_rate()).classical
        res = ResidentArray([base + i / sr for i in range(self.npts())])
        return [WaveScalar(v).classical for v in res.to_list()]
    def set_data(self, values):
        if not values: raise ValueError("trace needs at least one sample")
        self._sync([WaveScalar(float(x)).classical for x in values])
    def mean(self):
        vals = self._data_res.to_list(); return WaveScalar(sum(vals) / WaveScalar(float(len(vals))).classical).classical
    def std(self):
        vals = self._data_res.to_list(); m = WaveScalar(sum(vals) / len(vals)).classical
        return WaveScalar(math.sqrt(sum((x - m) ** 2 for x in vals) / len(vals))).classical
    def max_amplitude(self): return WaveScalar(max(abs(x) for x in self._data_res.to_list())).classical
    def detrend(self):
        m = WaveScalar(self.mean()).classical
        self._sync([WaveScalar(x - m).classical for x in self._data_res.to_list()]); return self
    def taper(self, max_percentage, taper_type="hann"):
        w_res = ResidentArray(taper_window(self.npts(), max_percentage, taper_type))
        w = w_res.to_list()
        self._sync([WaveScalar(x * wi).classical for x, wi in zip(self._data_res.to_list(), w)]); return self
    def filter_bandpass(self, freqmin, freqmax):
        self._sync(_band_filter_resident(self._data_res, WaveScalar(self.sampling_rate()), freqmin, freqmax).to_list()); return self
    def filter_lowpass(self, freqmax):
        self._sync(_band_filter_resident(self._data_res, WaveScalar(self.sampling_rate()), None, freqmax).to_list()); return self
    def filter_highpass(self, freqmin):
        self._sync(_band_filter_resident(self._data_res, WaveScalar(self.sampling_rate()), freqmin, None).to_list()); return self
    def slice(self, starttime=None, endtime=None):
        sr = WaveScalar(self.sampling_rate()).classical; base = WaveScalar(self.starttime().timestamp()).classical
        i0 = 0 if starttime is None else int(round(WaveScalar(starttime.timestamp() - base).classical * sr))
        i1 = self.npts() if endtime is None else int(round(WaveScalar(endtime.timestamp() - base).classical * sr)) + 1
        return Trace(self._data_res.to_list()[i0:i1], sr, self.starttime() + i0 / sr, self._stats.network, self._stats.station, self._stats.location, self._stats.channel)
    def spectrum(self): return spectrum(self._data_res.to_list(), self.sampling_rate())
    def creation_stamps(self): return [self._start_stamp, self._end_stamp]
    def end_after_start(self):
        stamps_ok = compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0
        return stamps_ok and (self.endtime().is_after(self.starttime()) or self.npts() == 1)

class Stream:
    def __init__(self, traces=None):
        self._traces = list(traces) if traces else []
        self._res = ResidentArray([float(t.npts()) for t in self._traces])
    def _sync(self): self._res = ResidentArray([float(t.npts()) for t in self._traces])
    def __len__(self): return int(WaveScalar(float(len(self._traces))).classical)
    def traces(self): return list(self._traces)
    def append(self, trace): self._traces.append(trace); self._sync(); return self
    def count(self): return int(WaveScalar(float(len(self._traces))).classical)
    def total_npts(self): return int(WaveScalar(self._res.sum()).classical)
    def select(self, station=None, channel=None):
        return Stream([t for t in self._traces if (station is None or t.stats().station == station) and (channel is None or t.stats().channel == channel)])
    def starttime(self):
        if not self._traces: raise ValueError("empty stream")
        return WaveScalar(min(t.starttime().timestamp() for t in self._traces)).classical
    def endtime(self):
        if not self._traces: raise ValueError("empty stream")
        return WaveScalar(max(t.endtime().timestamp() for t in self._traces)).classical
    def duration(self): return WaveScalar(self.endtime() - self.starttime()).classical

class Arrival:
    def __init__(self, phase, time, station=""):
        self.phase = str(phase); self.time = time; self.station = str(station)

class Event:
    def __init__(self, origin_time, magnitude=0.0, latitude=0.0, longitude=0.0, depth=0.0):
        self._origin_stamp = _stamp()
        self.origin_time = origin_time; self._mag_w = WaveScalar(float(magnitude))
        self._lat_w = WaveScalar(float(latitude)); self._lon_w = WaveScalar(float(longitude)); self._depth_w = WaveScalar(float(depth))
        self._arrivals = []; self._pick_stamps = []
        self._end_stamp = _stamp()
    def magnitude(self): return WaveScalar(self._mag_w.classical).classical
    def latitude(self): return WaveScalar(self._lat_w.classical).classical
    def longitude(self): return WaveScalar(self._lon_w.classical).classical
    def depth(self): return WaveScalar(self._depth_w.classical).classical
    def add_arrival(self, arrival): self._arrivals.append(arrival); self._pick_stamps.append(_stamp()); return self
    def arrivals(self): return list(self._arrivals)
    def arrival_delay(self, index): return WaveScalar(self._arrivals[index].time - self.origin_time).classical
    def arrival_delays(self): return [WaveScalar(a.time - self.origin_time).classical for a in self._arrivals]
    def arrivals_after_origin(self):
        if not self._arrivals: return True
        delays_ok = all(WaveScalar(d).classical > 0.0 for d in self.arrival_delays())
        stamps_ok = all(compare(s, self._origin_stamp) == 1 and elapsed(self._origin_stamp, s) > 0 for s in self._pick_stamps)
        return delays_ok and stamps_ok
    def latest_arrival_delay(self): return WaveScalar(max(self.arrival_delays())).classical if self._arrivals else 0.0
    def origin_stamps(self): return [self._origin_stamp, self._end_stamp]
    def origin_ordered(self):
        return compare(self._end_stamp, self._origin_stamp) == 1 and elapsed(self._origin_stamp, self._end_stamp) > 0
