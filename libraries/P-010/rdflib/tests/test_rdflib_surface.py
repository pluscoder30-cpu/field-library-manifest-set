
import rdflibfield as R
T=[["alice","knows","bob"],["alice","knows","carol"],["bob","knows","carol"],
   ["alice","age","30"],["bob","age","40"],["carol","age","35"],["alice","type","Person"]]
def test_triple_count(): assert R.triple_count(T)==7
def test_subject_count(): assert R.subject_count(T)==3
def test_predicate_count(): assert R.predicate_count(T)==3
def test_object_count(): assert R.object_count(T)==6
def test_term_count(): assert R.term_count(T)==10
def test_distinct_subjects(): assert R.distinct_subjects(T)==["alice","bob","carol"]
def test_has_triple(): assert R.has_triple(T,"alice","knows","bob") is True and R.has_triple(T,"bob","knows","alice") is False
def test_match_count_pred(): assert R.match_count(T,p="knows")==3
def test_match_count_subj_pred(): assert R.match_count(T,s="alice",p="age")==1
def test_select(): assert R.select_triples(T,p="type")==[["alice","type","Person"]]
def test_objects_for(): assert R.objects_for(T,"alice","knows")==["bob","carol"]
def test_subjects_for(): assert R.subjects_for(T,"knows","carol")==["alice","bob"]
def test_numeric_sum(): assert R.numeric_object_sum(T,"age")==105.0
def test_numeric_mean(): assert R.numeric_object_mean(T,"age")==35.0
def test_union_count(): assert R.union_count(T, [["alice","knows","bob"],["dan","knows","alice"]])==8
def test_intersection_count(): assert R.intersection_count(T, [["alice","knows","bob"],["x","y","z"]])==1
def test_ordered():
    R.triple_count(T); assert R.last_call_ordered() is True
