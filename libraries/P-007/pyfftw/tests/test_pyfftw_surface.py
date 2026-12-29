import cmath, math
import pyfftwfield as F
X=[1.0,0.0,0.0,0.0]
def close(a,b,t=1e-9): return all(abs(complex(x)-complex(y))<t for x,y in zip(a,b))
def test_fft_impulse(): assert close(F.fft(X),[1,1,1,1])
def test_fft_constant(): assert close(F.fft([1,1,1,1]),[4,0,0,0])
def test_ifft_roundtrip():
    x=[1.0,2.0,-1.0,0.5,3.0]; assert close(F.ifft(F.fft(x)),x)
def test_rfft_len(): assert len(F.rfft([1,2,3,4]))==3
def test_irfft_roundtrip():
    x=[1.0,2.0,3.0,4.0]; y=F.irfft(F.rfft(x),4); assert all(abs(a-b)<1e-9 for a,b in zip(x,y))
def test_fft2_roundtrip():
    m=[[1.0,2.0],[3.0,4.0]]; back=F.ifft2(F.fft2(m)); assert all(abs(back[i][j]-m[i][j])<1e-9 for i in range(2) for j in range(2))
def test_fftshift(): assert F.fftshift([0,1,2,3])==[2,3,0,1]
def test_ifftshift(): assert F.ifftshift([2,3,0,1])==[0,1,2,3]
def test_fftfreq(): assert F.fftfreq(4,1.0)==[0.0,0.25,-0.5,-0.25]
def test_plan_class():
    p=F.FFT([1,0,0,0]); out=p.execute(); assert close(out,[1,1,1,1]) and close(p.input_array,[1,0,0,0])
def test_digest(): assert len(F.plan_digest([1,2]))==64 and F.plan_digest([1,2])==F.plan_digest([1,2])
def test_stamps():
    F.fft([1,2,3]); assert F.last_run_ordered() is True and len(F.last_run_stamps())==2
