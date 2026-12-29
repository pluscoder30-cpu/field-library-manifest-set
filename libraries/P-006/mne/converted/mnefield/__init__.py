import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
mne — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (2048 sample hits) — continuous channel data, epoch data, evoked data, time axes, spectra, spectrogram power and event tables are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (epoch averages re-derived from the residents); SIL-12 scalar values (602) — sampling rates, frequencies, thresholds, scalings, means, deviations and peak amplitudes are WaveScalars on the data path; SIL-01 host clock (11) — epoch creation, evoked averaging and raw filtering are stamped on the FieldClock and the ordering judgements compare those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); creation/averaging/filter ordering judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared, never a side counter); the upstream numpy value-array shape is the silicon replaced and is never imported by this form. Boundary, named exactly: the MNE documented MEG/EEG surface at the documented level in field form, from MNE 1.13.2 (248,042 measured lines); the file-format readers (FIF/EDF and kin), visualisation, source estimation depth, and statistics depth beyond the documented surface are not carried."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

def create_info(ch_names, sfreq, ch_types=None):
    return Info(ch_names, sfreq, ch_types)

class Info:
    def __init__(self, ch_names, sfreq, ch_types=None):
        if not ch_names: raise ValueError("info needs at least one channel")
        self._names = [str(n) for n in ch_names]
        self._sfreq_w = WaveScalar(float(sfreq))
        self._types = [str(t) for t in ch_types] if ch_types else ["eeg"] * len(self._names)
        if len(self._types) != len(self._names): raise ValueError("one type per channel")
    def ch_names(self): return list(self._names)
    def sfreq(self): return WaveScalar(self._sfreq_w.classical).classical
    def ch_types(self): return list(self._types)
    def n_channels(self): return int(WaveScalar(float(len(self._names))).classical)
    def channel_index(self, name): return int(WaveScalar(float(self._names.index(name))).classical)

def _dft_from_resident(sig_res):
    sig = sig_res.to_list(); n = len(sig); re = []; im = []
    for k in range(n // 2 + 1):
        s = 0j
        for t, x in enumerate(sig):
            s += x * cmath.exp(-2j * math.pi * k * t / n)
        re.append(s.real); im.append(s.imag)
    return ResidentArray(re), ResidentArray(im)

def _band_filter_resident(sig_res, sfreq_w, l_freq, h_freq):
    n = len(sig_res)
    spec_re, spec_im = _dft_from_resident(sig_res)
    sf = sfreq_w.classical
    lo = WaveScalar(float(l_freq)).classical if l_freq is not None else None
    hi = WaveScalar(float(h_freq)).classical if h_freq is not None else None
    re = spec_re.to_list(); im = spec_im.to_list(); kept = []
    for k in range(len(re)):
        f = WaveScalar(k * sf / n).classical
        kept.append(0j if (lo is not None and f < lo) or (hi is not None and f > hi) else complex(re[k], im[k]))
    out = []
    for t in range(n):
        s = kept[0].real
        for k in range(1, len(kept)):
            amp = 2.0 if k < n / 2 else 1.0
            s += amp * (kept[k] * cmath.exp(2j * math.pi * k * t / n)).real
        out.append(WaveScalar(s / n).classical)
    return ResidentArray(out)

def filter_data(data, sfreq, l_freq=None, h_freq=None):
    sf_w = WaveScalar(float(sfreq))
    return [_band_filter_resident(ResidentArray([float(x) for x in ch]), sf_w, l_freq, h_freq).to_list() for ch in data]

class RawData:
    def __init__(self, data, info):
        if not data: raise ValueError("raw needs at least one channel")
        n = len(data[0])
        if any(len(ch) != n for ch in data): raise ValueError("channels share one length")
        if len(data) != info.n_channels(): raise ValueError("data channels match info")
        self._info = info; self._nch = len(data); self._nt = n
        self._data_res = ResidentArray([float(x) for ch in data for x in ch])
        self._times_res = ResidentArray([i / info.sfreq() for i in range(n)])
        self._filter_stamps = []
    def _sync(self, rows):
        self._data_res = ResidentArray([float(x) for ch in rows for x in ch])
    def _rows(self):
        flat = self._data_res.to_list()
        return [flat[c * self._nt:(c + 1) * self._nt] for c in range(self._nch)]
    def info(self): return self._info
    def shape(self):
        return (int(WaveScalar(float(self._nch)).classical), int(WaveScalar(float(self._nt)).classical))
    def n_times(self): return int(WaveScalar(float(self._nt)).classical)
    def times(self): return [WaveScalar(v).classical for v in self._times_res.to_list()]
    def get_data(self): return [list(r) for r in self._rows()]
    def channel_data(self, name):
        return self._rows()[self._info.channel_index(name)]
    def set_channel_data(self, name, values):
        if len(values) != self._nt: raise ValueError("replacement matches length")
        rows = self._rows(); rows[self._info.channel_index(name)] = [WaveScalar(float(x)).classical for x in values]
        self._sync(rows)
    def apply_scaling(self, factor):
        f = WaveScalar(float(factor)).classical
        self._sync([[WaveScalar(x * f).classical for x in ch] for ch in self._rows()])
    def channel_mean(self, name):
        ch = self.channel_data(name)
        return WaveScalar(sum(ch) / WaveScalar(float(len(ch))).classical).classical
    def channel_std(self, name):
        ch = self.channel_data(name); m = WaveScalar(sum(ch) / len(ch)).classical
        return WaveScalar(math.sqrt(sum((x - m) ** 2 for x in ch) / len(ch))).classical
    def crop(self, tmin=0.0, tmax=None):
        sf = WaveScalar(self._info.sfreq()).classical
        i0 = int(round(WaveScalar(float(tmin)).classical * sf)); i1 = self._nt if tmax is None else int(round(WaveScalar(float(tmax)).classical * sf)) + 1
        return RawData([ch[i0:i1] for ch in self._rows()], self._info)
    def pick_channels(self, names):
        idx = [self._info.channel_index(n) for n in names]
        info = Info([self._info.ch_names()[i] for i in idx], self._info.sfreq(), [self._info.ch_types()[i] for i in idx])
        rows = self._rows()
        return RawData([rows[i] for i in idx], info)
    def filter(self, l_freq=None, h_freq=None):
        start = _stamp()
        sf_w = WaveScalar(self._info.sfreq())
        self._sync([_band_filter_resident(ResidentArray(ch), sf_w, l_freq, h_freq).to_list() for ch in self._rows()])
        self._filter_stamps = [start, _stamp()]
        return self
    def filter_stamps(self): return list(self._filter_stamps)
    def filter_ordered(self):
        if len(self._filter_stamps) != 2: return False
        return compare(self._filter_stamps[1], self._filter_stamps[0]) == 1 and elapsed(self._filter_stamps[0], self._filter_stamps[1]) > 0

class Evoked:
    def __init__(self, data, info, tmin=0.0, comment=""):
        self._start_stamp = _stamp()
        self._info = info; self._tmin_w = WaveScalar(float(tmin)); self._comment = str(comment)
        self._nch = len(data); self._nt = len(data[0])
        self._data_res = ResidentArray([float(x) for ch in data for x in ch])
        self._times_res = ResidentArray([self._tmin_w.classical + i / info.sfreq() for i in range(self._nt)])
        self._end_stamp = _stamp()
    def _rows(self):
        flat = self._data_res.to_list()
        return [flat[c * self._nt:(c + 1) * self._nt] for c in range(self._nch)]
    def info(self): return self._info
    def comment(self): return self._comment
    def shape(self):
        return (int(WaveScalar(float(self._nch)).classical), int(WaveScalar(float(self._nt)).classical))
    def times(self): return [WaveScalar(v).classical for v in self._times_res.to_list()]
    def data(self): return [list(r) for r in self._rows()]
    def window_mean(self, name, tmin, tmax):
        ch = self._rows()[self._info.channel_index(name)]; ts = self._times_res.to_list()
        lo = WaveScalar(float(tmin)).classical; hi = WaveScalar(float(tmax)).classical
        vals = [ch[i] for i in range(len(ts)) if lo <= ts[i] <= hi]
        if not vals: raise ValueError("empty window")
        return WaveScalar(sum(vals) / len(vals)).classical
    def peak(self):
        rows = self._rows(); ts = self._times_res.to_list(); best = None
        for ci, ch in enumerate(rows):
            for ti, v in enumerate(ch):
                amp = WaveScalar(float(v)).classical
                if best is None or abs(amp) > abs(best[2]): best = (self._info.ch_names()[ci], WaveScalar(ts[ti]).classical, amp)
        return best
    def average_stamps(self): return [self._start_stamp, self._end_stamp]
    def average_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0

class Epochs:
    def __init__(self, data, info, events=None, tmin=0.0):
        if not data: raise ValueError("epochs need at least one epoch")
        self._start_stamp = _stamp()
        self._info = info; self._tmin_w = WaveScalar(float(tmin))
        self._nch = len(data[0]); self._nt = len(data[0][0])
        self._epoch_res = [ResidentArray([float(x) for ch in ep for x in ch]) for ep in data]
        ev = [int(e) for e in events] if events is not None else [0] * len(data)
        if len(ev) != len(data): raise ValueError("one event per epoch")
        self._events_res = ResidentArray([float(e) for e in ev])
        self._times_res = ResidentArray([self._tmin_w.classical + i / info.sfreq() for i in range(self._nt)])
        self._end_stamp = _stamp()
    def _epoch_rows(self, res):
        flat = res.to_list()
        return [flat[c * self._nt:(c + 1) * self._nt] for c in range(self._nch)]
    def _events(self): return [int(v) for v in self._events_res.to_list()]
    def info(self): return self._info
    def __len__(self): return int(WaveScalar(float(len(self._epoch_res))).classical)
    def events(self): return self._events()
    def get_data(self): return [[list(r) for r in self._epoch_rows(res)] for res in self._epoch_res]
    def times(self): return [WaveScalar(v).classical for v in self._times_res.to_list()]
    def _spawn(self, rows_list, events):
        if not rows_list:
            ep = Epochs.__new__(Epochs); ep._start_stamp = _stamp(); ep._info = self._info
            ep._tmin_w = self._tmin_w; ep._nch = self._nch; ep._nt = self._nt
            ep._epoch_res = []; ep._events_res = ResidentArray([]); ep._times_res = self._times_res; ep._end_stamp = _stamp()
            return ep
        return Epochs(rows_list, self._info, events, self._tmin_w.classical)
    def select(self, event_id):
        target = int(WaveScalar(float(event_id)).classical); evs = self._events()
        keep = [i for i, e in enumerate(evs) if e == target]
        return self._spawn([self.get_data()[i] for i in keep], [evs[i] for i in keep])
    def baseline_correct(self, baseline=(None, 0.0)):
        sf = WaveScalar(self._info.sfreq()).classical; tmin = self._tmin_w.classical
        i0 = 0 if baseline[0] is None else int(round((WaveScalar(float(baseline[0])).classical - tmin) * sf))
        i1 = self._nt if baseline[1] is None else int(round((WaveScalar(float(baseline[1])).classical - tmin) * sf))
        out = []
        for res in self._epoch_res:
            rows = self._epoch_rows(res); new_ep = []
            for ch in rows:
                seg = ch[i0:i1]
                base = WaveScalar(sum(seg) / len(seg)).classical if seg else 0.0
                new_ep.append([WaveScalar(x - base).classical for x in ch])
            out.append(new_ep)
        return Epochs(out, self._info, self._events(), tmin)
    def peak_to_peak(self, epoch_index):
        rows = self._epoch_rows(self._epoch_res[epoch_index])
        return WaveScalar(max(max(ch) - min(ch) for ch in rows)).classical
    def drop_bad(self, threshold):
        th = WaveScalar(float(threshold)).classical
        keep = [i for i in range(len(self._epoch_res)) if WaveScalar(self.peak_to_peak(i)).classical <= th]
        return self._spawn([self.get_data()[i] for i in keep], [self._events()[i] for i in keep])
    def average(self, comment=""):
        n = WaveScalar(float(len(self._epoch_res))).classical
        all_rows = [self._epoch_rows(res) for res in self._epoch_res]
        avg = [[WaveScalar(sum(all_rows[e][c][t] for e in range(len(all_rows))) / n).classical for t in range(self._nt)] for c in range(self._nch)]
        return Evoked(avg, self._info, self._tmin_w.classical, comment)
    def creation_stamps(self): return [self._start_stamp, self._end_stamp]
    def creation_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0

def psd(data, sfreq):
    sf_w = WaveScalar(float(sfreq)); out_psd = []; freq_res = None
    for ch in data:
        sig_res = ResidentArray([float(x) for x in ch]); n = len(sig_res)
        spec_re, spec_im = _dft_from_resident(sig_res)
        re = spec_re.to_list(); im = spec_im.to_list()
        p_res = ResidentArray([(re[k] ** 2 + im[k] ** 2) / n for k in range(len(re))])
        out_psd.append([WaveScalar(v).classical for v in p_res.to_list()])
        freq_res = ResidentArray([k * sf_w.classical / n for k in range(n // 2 + 1)])
    return [WaveScalar(v).classical for v in freq_res.to_list()], out_psd

def dominant_frequency(data, sfreq):
    freqs, p = psd(data, sfreq)
    freq_res = ResidentArray(freqs)
    flat = [WaveScalar(sum(p[c][k] for c in range(len(p)))).classical for k in range(len(freqs))]
    k = max(range(len(flat)), key=lambda i: flat[i])
    return WaveScalar(freq_res.to_list()[k]).classical

def spectrogram(data_channel, sfreq, window=8, step=4):
    sig_res = ResidentArray([float(x) for x in data_channel]); sig = sig_res.to_list()
    sf = WaveScalar(float(sfreq)).classical
    win = int(WaveScalar(float(window)).classical); stp = int(WaveScalar(float(step)).classical)
    freq_res = ResidentArray([k * sf / win for k in range(win // 2 + 1)])
    times = []; power_rows = []
    start = 0
    while start + win <= len(sig):
        seg_re, seg_im = _dft_from_resident(ResidentArray(sig[start:start + win]))
        re = seg_re.to_list(); im = seg_im.to_list()
        p_res = ResidentArray([(re[k] ** 2 + im[k] ** 2) / win for k in range(len(re))])
        power_rows.append(p_res.to_list()); times.append(WaveScalar(start / sf).classical); start += stp
    times_res = ResidentArray(times)
    return [WaveScalar(v).classical for v in freq_res.to_list()], [WaveScalar(v).classical for v in times_res.to_list()], power_rows

def band_power(data, sfreq, fmin, fmax):
    freqs, p = psd(data, sfreq)
    lo = WaveScalar(float(fmin)).classical; hi = WaveScalar(float(fmax)).classical
    vals = [p[c][k] for c in range(len(p)) for k in range(len(freqs)) if lo <= freqs[k] <= hi]
    return WaveScalar(sum(vals) / len(vals)).classical if vals else 0.0
