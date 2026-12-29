
from deadlock_handling import DeadlockSystem
def build_cycle():
    s=DeadlockSystem(); s.allocate("P1","R1"); s.allocate("P2","R2"); s.request("P1","R2"); s.request("P2","R1"); return s
def test_no_deadlock_when_acyclic():
    s=DeadlockSystem(); s.allocate("P1","R1"); s.request("P2","R1"); assert not s.is_deadlocked() and s.detect_cycle()==[]
def test_cycle_detected():
    s=build_cycle(); assert s.is_deadlocked(); c=s.detect_cycle(); assert c[0]==c[-1] and set(c)=={"P1","P2"}
def test_three_cycle():
    s=DeadlockSystem(); s.allocate("P1","R1"); s.allocate("P2","R2"); s.allocate("P3","R3")
    s.request("P1","R2"); s.request("P2","R3"); s.request("P3","R1"); assert set(s.detect_cycle())=={"P1","P2","P3"}
def test_recovery_breaks_cycle():
    s=build_cycle(); out=s.recover(); assert out["victim"] in ("P1","P2") and out["released"]; assert not s.is_deadlocked()
def test_recover_when_none():
    s=DeadlockSystem(); assert s.recover() is None
def test_request_free_resource_allocates():
    s=DeadlockSystem(); s.request("P1","R9"); assert s.owner["R9"]=="P1"
def test_double_allocate_rejected():
    import pytest; s=DeadlockSystem(); s.allocate("P1","R1")
    with pytest.raises(ValueError): s.allocate("P2","R1")
def test_self_request_no_cycle():
    s=DeadlockSystem(); s.allocate("P1","R1"); s.request("P1","R1"); assert not s.is_deadlocked()
