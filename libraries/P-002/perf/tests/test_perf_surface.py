import perffield as p
def test_attr_surface_and_validation():
    a=p.PerfEventAttr(type=p.PERF_TYPE_HARDWARE, config=p.PERF_COUNT_HW_CPU_CYCLES, sample_type=p.PERF_SAMPLE_IP|p.PERF_SAMPLE_TIME, sample_period=1000)
    assert a.is_sampling(); assert a.has_sample(p.PERF_SAMPLE_TIME); assert not a.has_sample(p.PERF_SAMPLE_ADDR)
    assert a.to_dict()["config"]==0
    try:
        p.PerfEventAttr(type=99); assert False
    except ValueError: pass
def test_counter_enable_disable_and_read():
    perf=p.new_perf(); c=perf.open_counter(p.PerfEventAttr(config=p.PERF_COUNT_HW_INSTRUCTIONS))
    c.add(10, enabled_time=100, running_time=100); assert c.read()["value"]==10
    c.disable(); c.add(5, enabled_time=10, running_time=10); assert c.read()["value"]==10
    c.enable(); c.add(5, enabled_time=10, running_time=10); assert c.read()["value"]==15
    c.reset(); assert c.read()=={"value":0,"time_enabled":0,"time_running":0,"id":c.id,"scaled_value":0.0,"lost":0}
def test_counter_scaling():
    perf=p.new_perf(); c=perf.open_counter(p.PerfEventAttr())
    c.add(10, enabled_time=100, running_time=50); assert c.scaled_value()==20.0; assert c.read()["scaled_value"]==20.0
def test_disabled_attr_starts_disabled():
    perf=p.new_perf(); c=perf.open_counter(p.PerfEventAttr(disabled=True)); assert not c.enabled; c.add(3); assert c.value==0; c.enable(); c.add(3); assert c.value==3
def test_ring_buffer_lost_and_order():
    r=p.RingBuffer(3)
    for i in range(5): r.write(p.PERF_RECORD_SAMPLE, time=i*10, data={"i":i})
    assert len(r)==3; assert r.lost==2; assert [x["time"] for x in r.records()]==[20,30,40]
def test_sampling_ring_and_ordering():
    perf=p.new_perf(); c=perf.open_counter(p.PerfEventAttr(sample_period=100))
    perf.record_sample(c.id, time=30, ip=0x30); perf.record_sample(c.id, time=10, ip=0x10); perf.record_sample(c.id, time=20, ip=0x20)
    assert [s["time"] for s in perf.ordered_samples()]==[10,20,30]
    assert [r["type"] for r in perf.ring.records()]==[p.PERF_RECORD_SAMPLE]*3
def test_stat_aggregation():
    perf=p.new_perf()
    a=perf.open_counter(p.PerfEventAttr(type=0, config=0)); b=perf.open_counter(p.PerfEventAttr(type=0, config=0)); d=perf.open_counter(p.PerfEventAttr(type=1, config=2))
    a.add(10, enabled_time=100, running_time=100); b.add(5, enabled_time=100, running_time=50); d.add(7, enabled_time=10, running_time=10)
    s=perf.stat(); assert s["0:0"]=={"value":15,"scaled_value":20.0,"count":2}; assert s["1:2"]["value"]==7
def test_host_boundary_contract():
    assert p.host_io_contract()=={"endpoint":"perf_event_open/PMU host boundary","kind":"guest contract","claimed_converted":False}
