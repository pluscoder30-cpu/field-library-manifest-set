import audittrailsfield as A
def _trail():
    t=[]; t=A.append_entry(t,"amy","create","r1"); t=A.append_entry(t,"bob","edit","r1"); t=A.append_entry(t,"amy","delete","r2"); return t
def test_append_seq(): assert [e["seq"] for e in _trail()]==[1,2,3]
def test_make_entry(): assert A.make_entry("amy","read","r9",7)=={"actor":"amy","action":"read","target":"r9","seq":7}
def test_count(): assert A.entry_count(_trail())==3 and A.entry_count([])==0
def test_count_by_actor(): assert A.count_by_actor(_trail(),"amy")==2 and A.count_by_actor(_trail(),"zed")==0
def test_count_by_action(): assert A.count_by_action(_trail(),"edit")==1
def test_has_actor(): assert A.has_actor(_trail(),"bob") is True and A.has_actor(_trail(),"zed") is False
def test_entries_for_actor(): assert len(A.entries_for_actor(_trail(),"amy"))==2
def test_unique_actors(): assert A.unique_actors(_trail())==["amy","bob"]
def test_verify_sequence(): assert A.verify_sequence(_trail()) is True
def test_verify_sequence_broken():
    t=_trail(); t[1]["seq"]=9; assert A.verify_sequence(t) is False
def test_first_last(): assert A.first_actor(_trail())=="amy" and A.last_actor(_trail())=="amy" and A.first_actor([])==""
def test_distinct_and_length(): assert A.distinct_action_count(_trail())==3 and A.action_length_sum(_trail())==len("create")+len("edit")+len("delete")
def test_ordered():
    A.entry_count(_trail()); assert A.last_call_ordered() is True
