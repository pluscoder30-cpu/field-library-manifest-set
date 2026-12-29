
import actionpotentialfield as S

def test_spikes(): assert S.spike_count([-70,0,40,-70,30],0)==2
def test_max(): assert S.max_voltage([-70,0,40])==40 and S.max_voltage([])==0
def test_min(): assert S.min_voltage([-70,0,40])==-70 and S.min_voltage([])==0
def test_total(): assert S.total_voltage([-70,0,40,-70])==-100
def test_amplitude(): assert S.amplitude(-70,40)==110
def test_duration(): assert S.duration(3,11)==8
def test_first_spike(): assert S.first_spike([-70,0,40],0)==2 and S.first_spike([-70,-10],0)==-1
def test_at_thr(): assert S.count_at_threshold([-70,0,40,0],0)==2
def test_is_spike(): assert S.is_spike(40,0) is True and S.is_spike(-10,0) is False
def test_interval(): assert S.spike_interval(5,17)==12 and S.total_spike_interval([12,8,10])==30
def test_vdiff(): assert S.voltage_difference(40,-70)==110
def test_refractory(): assert S.is_refractory(2,5) is True and S.is_refractory(7,5) is False
def test_margin_and_ordered():
    assert S.threshold_margin(40,0)==40 and S.threshold_margin(-10,0)==-10
    S.spike_count([40],0); assert S.last_call_ordered() is True
