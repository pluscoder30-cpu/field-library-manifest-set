
from interrupt_exception_handling import InterruptController, ExceptionTable
def test_dispatch_priority_order():
    c=InterruptController(); c.register("timer",lambda p:"T",priority=1); c.register("disk",lambda p:"D",priority=5)
    c.raise_interrupt("timer"); c.raise_interrupt("disk"); fired=c.dispatch()
    assert [f[0] for f in fired]==["disk","timer"] and c.pending_count()==0
def test_payload_passed():
    c=InterruptController(); c.register("kbd",lambda p:p.upper()); c.raise_interrupt("kbd","a")
    assert c.dispatch()==[("kbd","a","A")]
def test_masked_held_then_fires():
    c=InterruptController(); c.register("net",lambda p:"N"); c.mask("net"); c.raise_interrupt("net")
    assert c.dispatch()==[] and c.pending_count()==1
    c.unmask("net"); assert [f[0] for f in c.dispatch()]==["net"]
def test_unknown_vector():
    import pytest; c=InterruptController()
    with pytest.raises(KeyError): c.raise_interrupt("ghost")
def test_exception_nearest_ancestor():
    t=ExceptionTable(); t.register(Exception,lambda e:"base"); t.register(ValueError,lambda e:"value")
    assert t.handle(ValueError("x"))=="value" and t.handle(KeyError("k"))=="base"
def test_run_protected_ok_and_handled():
    t=ExceptionTable(); t.register(ZeroDivisionError,lambda e:"div0")
    assert t.run_protected(lambda: 6//2)==("ok",3)
    assert t.run_protected(lambda: 1//0)==("handled","div0")
def test_unhandled_reraises():
    import pytest; t=ExceptionTable()
    with pytest.raises(RuntimeError): t.handle(RuntimeError("boom"))
def test_log_records_dispatch():
    c=InterruptController(); c.register("a",lambda p:1); c.raise_interrupt("a"); c.dispatch(); assert c.log==[("a",None,1)]
