
import hapticfield as H
C=[[3,100,2,5],[0,200,1,0],[2,50,3,-2]]
def test_depth(): assert H.penetration_depth(7,10)==3 and H.penetration_depth(12,10)==0
def test_contact(): assert H.is_contact(3) is True and H.is_contact(0) is False
def test_force(): assert H.contact_force(3,100,2,5)==310 and H.contact_force(0,100,2,-10)==0
def test_rendered(): assert H.rendered_forces(C)==[310,0,94]
def test_total(): assert H.total_force(C)==404
def test_peak(): assert H.peak_force(C)==310 and H.peak_force([])==0
def test_mean(): assert H.mean_force(C)==134 and H.mean_force([])==0
def test_counts(): assert H.force_count(C)==3 and H.active_count(C)==2
def test_stiffest(): assert H.stiffest_index(C)==1
def test_ordered():
    H.total_force(C); assert H.last_call_ordered() is True
