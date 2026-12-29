
import forcefeedbackdeviceinterfacefield as S
F=[0,120,-250,80]
def test_clamp_high(): assert S.clamp_force(300,200)==200
def test_clamp_low(): assert S.clamp_force(-250,200)==-200
def test_clamp_in(): assert S.clamp_force(50,200)==50
def test_clamped(): assert S.clamp_forces(F,200)==[0,120,-200,80]
def test_total(): assert S.total_force(F)==-50
def test_peak(): assert S.peak_force(F)==250
def test_mean(): assert S.mean_force(F)==-13
def test_mean_empty(): assert S.mean_force([])==0
def test_command(): assert S.force_command(10,30,500,1000)==10
def test_command_clamped(): assert S.force_command(0,100,5000,100)==100
def test_count(): assert S.command_count(F)==4
def test_within(): assert S.is_within_limits([10,-20],200) is True
def test_not_within(): assert S.is_within_limits(F,200) is False
def test_state_idle(): assert S.device_state([0,0],200)==0
def test_state_active(): assert S.device_state([10,0],200)==1
def test_state_saturated(): assert S.device_state(F,200)==2
def test_ordered():
    S.total_force(F); assert S.last_call_ordered() is True
