
import octavebandfield as O
C=[125,250,500,1000,2000,4000,8000,16000]
def test_centres(): assert O.centre_frequencies()==C
def test_band_count(): assert O.band_count()==8
def test_centre_frequency(): assert O.centre_frequency(3)==1000
def test_upper_edge(): assert O.upper_edge(3)==1414
def test_lower_edge(): assert O.lower_edge(3)==707
def test_band_index_low(): assert O.band_index(100)==0
def test_band_index_mid(): assert O.band_index(1000)==3
def test_band_index_high(): assert O.band_index(20000)==7
def test_band_energies():
    assert O.band_energies([100,1000,1000,9000],[10,20,30,40])==[10,0,0,50,0,0,40,0]
def test_total_energy(): assert O.total_energy([10,20,30])==60
def test_band_level(): assert O.band_level_x100(100)==2000
def test_band_levels_zero(): assert O.band_levels([0,100])==[0,2000]
def test_dominant_band(): assert O.dominant_band([1,9,3])==1
def test_share(): assert O.band_share_x1000([10,30],0)==250
def test_ordered():
    O.centre_frequencies(); assert O.last_call_ordered() is True
