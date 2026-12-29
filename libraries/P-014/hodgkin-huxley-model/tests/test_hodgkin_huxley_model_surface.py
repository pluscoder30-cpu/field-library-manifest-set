
import hodgkinhuxleyfield as S

def test_total_g(): assert S.total_conductance([120,36,3])==159
def test_max_g(): assert S.max_conductance([120,36,3])==120 and S.max_conductance([])==0
def test_min_g(): assert S.min_conductance([120,36,3])==3 and S.min_conductance([])==0
def test_driving(): assert S.driving_force(-20,-115)==95
def test_current(): assert S.channel_current(10,-20,-115)==950
def test_total_current(): assert S.total_current([950,200,-50])==1100
def test_charge(): assert S.membrane_charge(2,30)==60
def test_gating(): assert S.gating_total([4,5,6])==15
def test_open_count(): assert S.count_open_channels([0,50,120,10],40)==2
def test_first_open(): assert S.first_open_channel([0,50,120],40)==1 and S.first_open_channel([0,10],40)==-1
def test_depolarized(): assert S.is_depolarized(-20,-70) is True and S.is_depolarized(-80,-70) is False
def test_gdiff_and_force(): assert S.conductance_difference(120,36)==84 and S.total_driving_force([-20,0],-115)==210
def test_open_and_ordered():
    assert S.is_channel_open(120,40) is True and S.is_channel_open(10,40) is False
    S.total_conductance([1]); assert S.last_call_ordered() is True
