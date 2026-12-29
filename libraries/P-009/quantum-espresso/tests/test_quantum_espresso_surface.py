import math, quantumespressofield as Q
def test_mp_count(): assert Q.monkhorst_pack_count([4,4,4])==64
def test_mp_nonsquare(): assert Q.monkhorst_pack_count([2,3,5])==30
def test_gmax(): assert abs(Q.pw_cutoff_gmax(30.0)-math.sqrt(30.0))<1e-12
def test_pw_count_positive():
    n=Q.pw_count(30.0,1000.0); assert isinstance(n,int) and n>100
def test_kinetic():
    ke=Q.kinetic_energies([[1.0,0.0,0.0],[0.0,2.0,0.0]]); assert ke==[0.5,2.0]
def test_fermi_at_fermi(): assert Q.fermi_occupation(1.0,1.0,0.1)==0.5
def test_fermi_cold(): assert Q.fermi_occupation(0.0,1.0,0.0)==1.0 and Q.fermi_occupation(2.0,1.0,0.0)==0.0
def test_dos_counts():
    c=Q.dos_counts([0.1,0.2,0.7,0.9],0.0,1.0,2); assert c==[2,2] and sum(c)==4
def test_total_energy(): assert abs(Q.total_energy([1.5,-0.5,2.0])-3.0)<1e-12
def test_band_gap(): assert abs(Q.band_gap(1.0,2.4)-1.4)<1e-12
def test_crystal():
    cr=Q.Crystal([[2.0,0,0],[0,3.0,0],[0,0,4.0]],[[0,0,0],[0.5,0.5,0.5]])
    assert abs(cr.volume()-24.0)<1e-9 and cr.n_atoms()==2
def test_call_stamps_ordered():
    Q.total_energy([1.0]); assert Q.last_call_ordered() is True
