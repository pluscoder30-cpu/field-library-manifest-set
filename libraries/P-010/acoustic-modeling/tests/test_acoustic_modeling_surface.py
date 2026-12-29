
import acousticmodelfield as A
U=[["a",[0,0],[1,1]],["b",[10,10],[1,1]],["c",[5,0],[2,1]]]
def test_score_exact(): assert A.frame_score([0,0],[0,0],[1,1])==0
def test_score_negative(): assert A.frame_score([3,4],[0,0],[1,1])==-25
def test_score_weighted(): assert A.frame_score([3,4],[0,0],[2,1])==-34
def test_unit_total(): assert A.unit_total([[0,0],[3,4]],[0,0],[1,1])==-25
def test_score_units(): assert A.score_units([0,0],U)==[0,-200,-50]
def test_best_unit(): assert A.best_unit([9,11],U)=="b"
def test_best_unit_first(): assert A.best_unit([0,0],U)=="a"
def test_best_score(): assert A.best_score([0,0],U)==0
def test_classify(): assert A.classify([[9,10],[10,9]],U)=="b"
def test_average(): assert A.average_score_x1000([[0,0],[3,4]],[0,0],[1,1])==-12500
def test_average_empty(): assert A.average_score_x1000([],[0,0],[1,1])==0
def test_likelihood_exact(): assert A.likelihood_x1000000([0,0],[0,0],[1,1])==1000000
def test_likelihood_less(): assert 0<A.likelihood_x1000000([3,4],[0,0],[1,1])<1000000
def test_counts(): assert A.frame_count([[1,2],[3,4]])==2 and A.unit_count(U)==3
def test_ordered():
    A.frame_score([1,2],[0,0],[1,1]); assert A.last_call_ordered() is True
