
from kernel_timers_watchdogs import TimerService, Watchdog
def test_one_shot_fires_once():
    s=TimerService(); s.add_timer("a",3); assert s.advance(2)==[]; assert s.advance(1)==[("a",3)]; assert s.advance(3)==[]
def test_periodic_refires():
    s=TimerService(); s.add_timer("p",2,periodic=True); s.advance(5); assert s.fired==[("p",2),("p",4)]
def test_order_by_due():
    s=TimerService(); s.add_timer("late",5); s.add_timer("early",1); s.advance(5); assert [n for n,_ in s.fired]==["early","late"]
def test_cancel():
    s=TimerService(); s.add_timer("c",2); assert s.cancel("c") and not s.cancel("c"); assert s.advance(3)==[]
def test_zero_delay_rejected():
    import pytest
    with pytest.raises(ValueError): TimerService().add_timer("z",0)
def test_watchdog_expires_unfed():
    w=Watchdog(3); assert not w.tick(2); assert w.tick(1) and w.expired and w.expirations==[3]
def test_watchdog_feed_resets():
    w=Watchdog(3); w.tick(2); w.feed(); assert not w.tick(2) and w.remaining()==1
def test_watchdog_expires_once_per_feed_cycle():
    w=Watchdog(2); w.tick(5); assert w.expirations==[2] or w.expirations==[5]
