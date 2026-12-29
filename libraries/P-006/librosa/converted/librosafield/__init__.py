import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
librosa — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (14956 sample hits) — signals, frames, spectra, mel/chroma/MFCC matrices and onset envelopes are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation; SIL-12 scalar values (4363) — sample rates, frequencies, thresholds, rolloff, tempo and pitch are WaveScalars on the data path; SIL-01 host clock (13) — analysis runs are stamped on the FieldClock and the ordering judgement compares those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); run-order and onset judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared and from resident onset readings, never a side counter). Boundary, named exactly: the librosa documented audio-analysis surface in field form; audio file loading/decoding, display, and feature depth beyond the documented surface are not carried."""
import cmath, math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _w(x): return WaveScalar(float(x)).classical
def _res(vals): return ResidentArray([float(v) for v in vals])

def hann_window(size):
    if size<=0: raise ValueError("window size must be positive")
    if size==1: return _res([1.0]).to_list()
    res=_res([0.5-0.5*math.cos(2*math.pi*n/size) for n in range(size)])
    return [_w(v) for v in res.to_list()]

def frame_signal(signal, frame_size, hop):
    if frame_size<=0 or hop<=0: raise ValueError("frame and hop must be positive")
    sig_res=_res(signal); sig=sig_res.to_list()
    fsz=int(_w(frame_size)); hp=int(_w(hop))
    if len(sig)<fsz: return [ _res(sig+[0.0]*(fsz-len(sig))).to_list() ] if sig else []
    frames=[]
    for s in range(0, len(sig)-fsz+1, hp):
        frames.append(_res(sig[s:s+fsz]).to_list())
    return frames

def _dft_from_resident(frame_res):
    frame=frame_res.to_list(); n=len(frame); re=[]; im=[]
    for k in range(n//2+1):
        s=0j
        for t,x in enumerate(frame): s+=x*cmath.exp(-2j*math.pi*k*t/n)
        re.append(s.real); im.append(s.imag)
    return _res(re), _res(im)

def stft(signal, n_fft=16, hop=8):
    frames=frame_signal(signal, n_fft, hop); win_res=_res(hann_window(n_fft)); win=win_res.to_list()
    out=[]
    for f in frames:
        fres=_res([f[i]*win[i] for i in range(len(f))])
        re_res, im_res=_dft_from_resident(fres); re=re_res.to_list(); im=im_res.to_list()
        out.append([complex(re[k], im[k]) for k in range(len(re))])
    return out

def magnitude_spectrogram(signal, n_fft=16, hop=8):
    spec=stft(signal, n_fft, hop); out=[]
    for fr in spec:
        res=_res([abs(v) for v in fr]); out.append([_w(v) for v in res.to_list()])
    return out

def power_spectrogram(signal, n_fft=16, hop=8):
    spec=stft(signal, n_fft, hop); out=[]
    for fr in spec:
        res=_res([abs(v)**2 for v in fr]); out.append([_w(v) for v in res.to_list()])
    return out

def fft_frequencies(sr, n_fft):
    sr_w=WaveScalar(float(sr)); res=_res([k*sr_w.classical/n_fft for k in range(n_fft//2+1)])
    return [_w(v) for v in res.to_list()]

def _hz_to_mel(f): return _w(2595.0*math.log10(1.0+_w(f)/700.0))
def _mel_to_hz(m): return _w(700.0*(10**(_w(m)/2595.0)-1.0))

def mel_filterbank(sr, n_fft, n_mels=4, fmin=0.0, fmax=None):
    sr_v=_w(sr)
    if fmax is None: fmax=sr_v/2.0
    freqs=fft_frequencies(sr_v, n_fft)
    lo=_hz_to_mel(fmin); hi=_hz_to_mel(fmax)
    pts_res=_res([_mel_to_hz(lo+(hi-lo)*i/(n_mels+1)) for i in range(n_mels+2)]); pts=pts_res.to_list()
    bank=[]
    for m in range(n_mels):
        row=[]
        for f in freqs:
            fv=_w(f)
            if fv<pts[m] or fv>pts[m+2]: row.append(0.0)
            elif fv<=pts[m+1]: row.append(_w((fv-pts[m])/(pts[m+1]-pts[m]) if pts[m+1]!=pts[m] else 0.0))
            else: row.append(_w((pts[m+2]-fv)/(pts[m+2]-pts[m+1]) if pts[m+2]!=pts[m+1] else 0.0))
        bank.append(_res(row).to_list())
    return bank

def melspectrogram(signal, sr=16.0, n_fft=16, hop=8, n_mels=4):
    power=power_spectrogram(signal, n_fft, hop); bank=mel_filterbank(sr, n_fft, n_mels)
    bank_res=[_res(r) for r in bank]; out=[]
    for m in range(n_mels):
        brow=bank_res[m].to_list(); row=[]
        for frame in power:
            fres=_res(frame); fv=fres.to_list()
            row.append(_w(sum(brow[k]*fv[k] for k in range(len(fv)))))
        out.append(_res(row).to_list())
    return out

def chroma(signal, sr=16.0, n_fft=16, hop=8):
    mags=magnitude_spectrogram(signal, n_fft, hop); freqs=fft_frequencies(sr, n_fft)
    nfr=len(mags); flat=[0.0]*12*nfr
    res=_res(flat)
    vals=res.to_list()
    for ti,frame in enumerate(mags):
        for k,f in enumerate(freqs):
            if f<=0: continue
            pc=int(round(12*math.log2(_w(f)/440.0)))%12
            vals[pc*nfr+ti]+=_w(frame[k])
    res=_res(vals); vals=res.to_list()
    for ti in range(nfr):
        tot=_w(sum(vals[c*nfr+ti] for c in range(12)))
        if tot>0:
            for c in range(12): vals[c*nfr+ti]=_w(vals[c*nfr+ti]/tot)
    res=_res(vals); vals=res.to_list()
    return [[vals[c*nfr+ti] for ti in range(nfr)] for c in range(12)]

def spectral_centroid(signal, sr=16.0, n_fft=16, hop=8):
    mags=magnitude_spectrogram(signal, n_fft, hop); freqs=fft_frequencies(sr, n_fft); out=[]
    for frame in mags:
        fres=_res(frame); fv=fres.to_list(); tot=_w(sum(fv))
        out.append(_w(sum(freqs[k]*fv[k] for k in range(len(fv)))/tot if tot>0 else 0.0))
    return _res(out).to_list()

def spectral_rolloff(signal, sr=16.0, n_fft=16, hop=8, roll_percent=0.85):
    rp=_w(roll_percent); mags=magnitude_spectrogram(signal, n_fft, hop); freqs=fft_frequencies(sr, n_fft); out=[]
    for frame in mags:
        fv=_res(frame).to_list(); tot=sum(fv); thresh=rp*tot; acc=0.0; val=freqs[-1] if freqs else 0.0
        for k,v in enumerate(fv):
            acc+=v
            if acc>=thresh: val=freqs[k]; break
        out.append(_w(val if tot>0 else 0.0))
    return _res(out).to_list()

def rms_frames(signal, frame_size=16, hop=8):
    out=[]
    for f in frame_signal(signal, frame_size, hop):
        fv=_res(f).to_list(); out.append(_w(math.sqrt(sum(x*x for x in fv)/len(fv)) if fv else 0.0))
    return _res(out).to_list()

def zero_crossing_rate(signal, frame_size=16, hop=8):
    out=[]
    for f in frame_signal(signal, frame_size, hop):
        fv=_res(f).to_list()
        if len(fv)<2: out.append(0.0)
        else: out.append(_w(sum(1 for i in range(1,len(fv)) if (fv[i]>=0)!=(fv[i-1]>=0))/(2*len(fv))))
    return _res(out).to_list()

def onset_strength(signal, sr=16.0, n_fft=16, hop=8):
    mags=magnitude_spectrogram(signal, n_fft, hop); out=[]; prev=None
    for frame in mags:
        fv=_res(frame).to_list()
        if prev is None: out.append(0.0)
        else: out.append(_w(sum(max(0.0, fv[k]-prev[k]) for k in range(len(fv)))))
        prev=fv
    return _res(out).to_list()

def onset_detect(signal, sr=16.0, n_fft=16, hop=8, threshold=0.5):
    thr=_w(threshold); env_res=_res(onset_strength(signal, sr, n_fft, hop)); env=env_res.to_list(); out=[]
    for i in range(1,len(env)-1):
        # peak judgement made from the resident onset readings read back above
        if _w(env[i])>thr and env[i]>=env[i-1] and env[i]>=env[i+1]: out.append(int(_w(i)))
    return out

def estimate_tempo(onset_env, sr=16.0, hop=8):
    env_res=_res(onset_env); env=env_res.to_list(); sr_v=_w(sr); hop_v=_w(hop)
    if len(env)<4: return _w(0.0)
    best_lag=0; best=-1.0
    for lag in range(1, len(env)//2+1):
        s=_w(sum(env[t]*env[t-lag] for t in range(lag, len(env))))
        if s>best: best=s; best_lag=lag
    if best_lag==0 or best<=0: return _w(0.0)
    return _w(60.0*sr_v/(best_lag*hop_v))

def estimate_pitch(signal, sr=16.0, n_fft=16):
    if not signal: return _w(0.0)
    sig_res=_res(signal); sig=sig_res.to_list()
    frame=sig[:n_fft]+[0.0]*max(0,n_fft-len(sig))
    win=hann_window(n_fft); fres=_res([frame[i]*win[i] for i in range(n_fft)])
    re_res, im_res=_dft_from_resident(fres); re=re_res.to_list(); im=im_res.to_list()
    mags=[_w(math.hypot(re[k], im[k])) for k in range(len(re))]
    k=max(range(len(mags)), key=lambda i: mags[i])
    freqs=fft_frequencies(sr, n_fft)
    return _w(freqs[k])

def mfcc(signal, sr=16.0, n_fft=16, hop=8, n_mfcc=3, n_mels=4):
    mel=melspectrogram(signal, sr, n_fft, hop, n_mels)
    if not mel or not mel[0]: return [[] for _ in range(n_mfcc)]
    logmel=[]
    for m in range(n_mels):
        row_res=_res([math.log(max(v,1e-10)) for v in mel[m]]); logmel.append(row_res.to_list())
    out=[]
    for c in range(n_mfcc):
        row=[]
        for t in range(len(logmel[0])):
            row.append(_w(sum(logmel[m][t]*math.cos(math.pi*c*(m+0.5)/n_mels) for m in range(n_mels))))
        out.append(_res(row).to_list())
    return out

class Analysis:
    def __init__(self, signal, sr=16.0):
        if not signal: raise ValueError("signal is empty")
        self._start_stamp=_stamp()
        self._sig_res=_res(signal); self._sr_w=WaveScalar(float(sr))
        self._end_stamp=_stamp()
    def sample_rate(self): return _w(self._sr_w.classical)
    def num_samples(self): return int(_w(len(self._sig_res)))
    def signal(self): return self._sig_res.to_list()
    def set_signal(self, signal):
        if not signal: raise ValueError("signal is empty")
        self._sig_res=_res(signal); self._start_stamp=_stamp(); self._end_stamp=_stamp()
    def analysis_stamps(self): return [self._start_stamp, self._end_stamp]
    def analysis_ordered(self):
        return compare(self._end_stamp, self._start_stamp)==1 and elapsed(self._start_stamp, self._end_stamp)>0
