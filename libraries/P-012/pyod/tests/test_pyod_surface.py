
import pyodfield as S
def test_count(): assert S.score_count([10,20,30])==3
def test_total(): assert S.score_total([10,20,30])==60
def test_max(): assert S.max_score([10,45,30])==45 and S.max_score([])==0
def test_min(): assert S.min_score([10,45,30])==10 and S.min_score([])==0
def test_outlier_count(): assert S.outlier_count([10,90,30,95],50)==2 and S.outlier_count([1,2],50)==0
def test_is_outlier(): assert S.is_outlier(90,50) is True and S.is_outlier(50,50) is False
def test_first_outlier(): assert S.first_outlier_index([10,20,90],50)==2 and S.first_outlier_index([1,2],50)==-1
def test_outlier_total(): assert S.outlier_total([10,90,30,95],50)==185
def test_mean(): assert S.mean_score([10,20,30])==20 and S.mean_score([10,21])==15 and S.mean_score([])==0
def test_all_below(): assert S.all_below([1,2,3],5) is True and S.all_below([1,9],5) is False and S.all_below([],5) is True
def test_threshold_count(): assert S.threshold_count([50,10,50],50)==2
def test_outlier_zero(): assert S.first_outlier_index([99,1],50)==0
def test_ordered():
    S.score_count([1]); assert S.last_call_ordered() is True
