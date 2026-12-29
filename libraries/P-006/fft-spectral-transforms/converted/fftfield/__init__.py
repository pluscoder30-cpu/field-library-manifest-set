import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""fft-spectral-transforms — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase. Roads applied: SIL-07 value arrays (dominant) — the input sequence, the twiddle quantities, and every butterfly stage's real and imaginary parts are ResidentArrays in the holographic address spacing in the holographic store; each stage's values are re-derived from the residents and the stage result is re-synced into its residents before the next stage reads it; SIL-12 scalar values — sample rates, bin frequencies, magnitudes, phases and window coefficients are WaveScalars on the data path, read back at their classical limit; SIL-01 form carried with these roads — transform runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. The transform is resonance computation: at each butterfly the two resident quantities and the twiddle quantity meet and resolve by their products in motion, and the spectrum is read back out of the form. Field-native (CONCEPT, no upstream source): the documented FFT and spectral-transform surface built in field physics; its concrete priced neighbours essentia and gnuradio (Board P-006) are named in the record."""
import math
from sil01_host_clock import FieldClock, elapsed as _clock_elapsed, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
 st=_CLOCK.now(); _STAMPS.append(st); return st
def _res(values): return ResidentArray([float(v) for v in values])
def _wave(x): return WaveScalar(float(x)).classical
def _is_pow2(n): return n >= 1 and (n & (n - 1)) == 0

def _fft_residents(re_res, im_res, inverse=False):
 n = len(re_res)
 # bit-reversal permutation, read from the residents and re-synced
 re = re_res.to_list(); im = im_res.to_list()
 j = 0
 for i in range(1, n):
  bit = n >> 1
  while j & bit: j ^= bit; bit >>= 1
  j |= bit
  if i < j: re[i], re[j] = re[j], re[i]; im[i], im[j] = im[j], im[i]
 re_res = _res(re); im_res = _res(im)
 size = 2
 while size <= n:
  ang = (2.0 * math.pi / size) if inverse else (-2.0 * math.pi / size)
  tw_re = _res([_wave(math.cos(ang * k)) for k in range(size // 2)])
  tw_im = _res([_wave(math.sin(ang * k)) for k in range(size // 2)])
  re = re_res.to_list(); im = im_res.to_list()
  twr = tw_re.to_list(); twi = tw_im.to_list()
  out_re = list(re); out_im = list(im)
  for base in range(0, n, size):
   for k in range(size // 2):
    ur = re[base + k]; ui = im[base + k]
    xr = re[base + k + size // 2]; xi = im[base + k + size // 2]
    vr = _wave(xr * twr[k] - xi * twi[k]); vi = _wave(xr * twi[k] + xi * twr[k])
    out_re[base + k] = _wave(ur + vr); out_im[base + k] = _wave(ui + vi)
    out_re[base + k + size // 2] = _wave(ur - vr); out_im[base + k + size // 2] = _wave(ui - vi)
  re_res = _res(out_re); im_res = _res(out_im)
  size *= 2
 if inverse:
  scale = _wave(1.0 / n)
  re_res = _res([_wave(v * scale) for v in re_res.to_list()])
  im_res = _res([_wave(v * scale) for v in im_res.to_list()])
 return re_res, im_res

def _spectrum_residents(signal):
 sig_re = _res([complex(v).real for v in signal]); sig_im = _res([complex(v).imag for v in signal])
 if _is_pow2(len(sig_re)):
  return _fft_residents(sig_re, sig_im)
 n = len(sig_re); sig = sig_re.to_list(); sig_i = sig_im.to_list()
 out_re = []; out_im = []
 for k in range(n):
  tw_re = _res([_wave(math.cos(-2.0 * math.pi * k * t / n)) for t in range(n)])
  tw_im = _res([_wave(math.sin(-2.0 * math.pi * k * t / n)) for t in range(n)])
  twr = tw_re.to_list(); twi = tw_im.to_list()
  sr = 0.0; si = 0.0
  for t in range(n):
   sr += _wave(sig[t] * twr[t] - sig_i[t] * twi[t]); si += _wave(sig[t] * twi[t] + sig_i[t] * twr[t])
  out_re.append(_wave(sr)); out_im.append(_wave(si))
 return _res(out_re), _res(out_im)

def _to_complex(re_res, im_res):
 re = re_res.to_list(); im = im_res.to_list()
 return [complex(re[i], im[i]) for i in range(len(re))]

def dft(signal):
 if not signal: raise ValueError("signal is empty")
 sig_re = _res([complex(v).real for v in signal]); sig_im = _res([complex(v).imag for v in signal])
 n = len(sig_re); sig = sig_re.to_list(); sig_i = sig_im.to_list()
 out_re = []; out_im = []
 for k in range(n):
  tw_re = _res([_wave(math.cos(-2.0 * math.pi * k * t / n)) for t in range(n)])
  tw_im = _res([_wave(math.sin(-2.0 * math.pi * k * t / n)) for t in range(n)])
  twr = tw_re.to_list(); twi = tw_im.to_list()
  sr = 0.0; si = 0.0
  for t in range(n):
   sr += _wave(sig[t] * twr[t] - sig_i[t] * twi[t]); si += _wave(sig[t] * twi[t] + sig_i[t] * twr[t])
  out_re.append(_wave(sr)); out_im.append(_wave(si))
 return _to_complex(_res(out_re), _res(out_im))

def idft(spectrum):
 if not spectrum: raise ValueError("spectrum is empty")
 in_re = _res([complex(v).real for v in spectrum]); in_im = _res([complex(v).imag for v in spectrum])
 n = len(in_re); re = in_re.to_list(); im = in_im.to_list()
 out_re = []; out_im = []
 for t in range(n):
  tw_re = _res([_wave(math.cos(2.0 * math.pi * k * t / n)) for k in range(n)])
  tw_im = _res([_wave(math.sin(2.0 * math.pi * k * t / n)) for k in range(n)])
  twr = tw_re.to_list(); twi = tw_im.to_list()
  sr = 0.0; si = 0.0
  for k in range(n):
   sr += _wave(re[k] * twr[k] - im[k] * twi[k]); si += _wave(re[k] * twi[k] + im[k] * twr[k])
  out_re.append(_wave(sr / n)); out_im.append(_wave(si / n))
 return _to_complex(_res(out_re), _res(out_im))

def fft(signal):
 if not signal: raise ValueError("signal is empty")
 if not _is_pow2(len(signal)): raise ValueError("FFT length is a power of two")
 sig_re = _res([complex(v).real for v in signal]); sig_im = _res([complex(v).imag for v in signal])
 re_res, im_res = _fft_residents(sig_re, sig_im)
 return _to_complex(re_res, im_res)

def ifft(spectrum):
 if not spectrum: raise ValueError("spectrum is empty")
 if not _is_pow2(len(spectrum)): raise ValueError("IFFT length is a power of two")
 in_re = _res([complex(v).real for v in spectrum]); in_im = _res([-complex(v).imag for v in spectrum])
 re_res, im_res = _fft_residents(in_re, in_im)
 out_re = re_res.to_list(); out_im = im_res.to_list()
 n = len(out_re)
 return [complex(_wave(out_re[i] / n), _wave(-out_im[i] / n)) for i in range(n)]

def rfft(signal):
 if not signal: raise ValueError("signal is empty")
 re_res, im_res = _spectrum_residents(signal)
 full = _to_complex(re_res, im_res)
 return full[:len(signal) // 2 + 1]

def magnitude_spectrum(signal):
 re_res, im_res = _spectrum_residents(signal)
 re = re_res.to_list(); im = im_res.to_list(); half = len(re) // 2 + 1
 return [_wave(math.hypot(re[k], im[k])) for k in range(half)]

def phase_spectrum(signal):
 re_res, im_res = _spectrum_residents(signal)
 re = re_res.to_list(); im = im_res.to_list(); half = len(re) // 2 + 1
 return [_wave(math.atan2(im[k], re[k])) for k in range(half)]

def power_spectrum(signal):
 re_res, im_res = _spectrum_residents(signal)
 re = re_res.to_list(); im = im_res.to_list(); half = len(re) // 2 + 1; n = len(re)
 return [_wave((re[k] ** 2 + im[k] ** 2) / n) for k in range(half)]

def frequency_bins(n, sample_rate):
 if int(n) < 1: raise ValueError("n starts at 1")
 fs_w = WaveScalar(float(sample_rate)); count = int(_wave(int(n)))
 bin_res = _res([k * fs_w.classical / count for k in range(count // 2 + 1)])
 return [_wave(v) for v in bin_res.to_list()]

def fft_frequencies(n, sample_rate):
 if int(n) < 1: raise ValueError("n starts at 1")
 fs_w = WaveScalar(float(sample_rate)); count = int(_wave(int(n)))
 bin_res = _res([(k if k <= count // 2 else k - count) * fs_w.classical / count for k in range(count)])
 return [_wave(v) for v in bin_res.to_list()]

def rectangular_window(n):
 if int(n) < 1: raise ValueError("window length starts at 1")
 return _res([_wave(1.0)] * int(n)).to_list()

def hann_window(n):
 if int(n) < 1: raise ValueError("window length starts at 1")
 n = int(_wave(int(n)))
 if n == 1: return [1.0]
 coef_res = _res([_wave(0.5 - 0.5 * math.cos(2.0 * math.pi * i / (n - 1))) for i in range(n)])
 return [_wave(v) for v in coef_res.to_list()]

def hamming_window(n):
 if int(n) < 1: raise ValueError("window length starts at 1")
 n = int(_wave(int(n)))
 if n == 1: return [1.0]
 coef_res = _res([_wave(0.54 - 0.46 * math.cos(2.0 * math.pi * i / (n - 1))) for i in range(n)])
 return [_wave(v) for v in coef_res.to_list()]

def blackman_window(n):
 if int(n) < 1: raise ValueError("window length starts at 1")
 n = int(_wave(int(n)))
 if n == 1: return [1.0]
 coef_res = _res([_wave(0.42 - 0.5 * math.cos(2.0 * math.pi * i / (n - 1)) + 0.08 * math.cos(4.0 * math.pi * i / (n - 1))) for i in range(n)])
 return [_wave(v) for v in coef_res.to_list()]

WINDOWS = ["rectangular", "hann", "hamming", "blackman"]

def window(name, n):
 if name == "rectangular": return rectangular_window(n)
 if name == "hann": return hann_window(n)
 if name == "hamming": return hamming_window(n)
 if name == "blackman": return blackman_window(n)
 raise ValueError("unknown window")

def apply_window(signal, win):
 if len(signal) != len(win): raise ValueError("window matches signal length")
 sig_res = _res(signal); win_res = _res(win)
 sv = sig_res.to_list(); wv = win_res.to_list()
 out_res = _res([_wave(sv[i] * wv[i]) for i in range(len(sv))])
 return out_res.to_list()

class SpectralTransform:
 def __init__(self, signal, sample_freq):
  if not signal: raise ValueError("signal is empty")
  self._start_stamp = _stamp()
  self._sig_res = _res([complex(x).real for x in signal])
  self._fs_w = WaveScalar(float(sample_freq))
  self._spec_re, self._spec_im = _spectrum_residents(signal)
  n = len(self._sig_res)
  self._freq_res = _res([k * self._fs_w.classical / n for k in range(n // 2 + 1)])
  self._end_stamp = _stamp()
 def num_samples(self): return int(_wave(len(self._sig_res)))
 def sample_freq(self): return _wave(self._fs_w.classical)
 def spectrum(self):
  full = _to_complex(self._spec_re, self._spec_im)
  return full[:len(full) // 2 + 1]
 def magnitudes(self):
  re = self._spec_re.to_list(); im = self._spec_im.to_list(); half = len(re) // 2 + 1
  return [_wave(math.hypot(re[k], im[k])) for k in range(half)]
 def phases(self):
  re = self._spec_re.to_list(); im = self._spec_im.to_list(); half = len(re) // 2 + 1
  return [_wave(math.atan2(im[k], re[k])) for k in range(half)]
 def power_spectrum(self):
  re = self._spec_re.to_list(); im = self._spec_im.to_list(); half = len(re) // 2 + 1; n = len(re)
  return [_wave((re[k] ** 2 + im[k] ** 2) / n) for k in range(half)]
 def freq_bins(self): return [_wave(v) for v in self._freq_res.to_list()]
 def dominant_frequency(self):
  mags = self.magnitudes(); k = max(range(len(mags)), key=lambda i: mags[i])
  return _wave(self._freq_res.to_list()[k])
 def analysis_stamps(self): return [self._start_stamp, self._end_stamp]
 def analysis_ordered(self):
  return _clock_compare(self._end_stamp, self._start_stamp) == 1 and _clock_elapsed(self._start_stamp, self._end_stamp) > 0
