import math
import gnuradiofield as G

SIG = [1.0, 2.0, 3.0, 4.0]

def test_source_produce_and_repeat():
    s = G.VectorSource(SIG); assert s.data() == SIG and s.produce() == SIG and s.produce(2) == [1.0, 2.0]
    r = G.VectorSource([1.0, 2.0], repeat=True); assert r.repeat() is True and r.produce(5) == [1.0, 2.0, 1.0, 2.0, 1.0]
def test_multiply_const_gain():
    m = G.MultiplyConst(2.5); assert m.gain == 2.5 and m.process(SIG) == [2.5, 5.0, 7.5, 10.0]
    m.gain = 0.5; assert m.process([2.0]) == [1.0]
def test_add_blocks():
    assert G.AddBlocks().process([1.0, 2.0], [10.0, 20.0]) == [11.0, 22.0]
def test_add_blocks_length_mismatch():
    try: G.AddBlocks().process([1.0], [1.0, 2.0]); assert False
    except ValueError: pass
def test_fir_identity_and_moving():
    f = G.FIRFilter([1.0]); assert f.taps() == [1.0] and f.process(SIG) == SIG
    g = G.FIRFilter([0.5, 0.5]); out = g.process(SIG); assert out[0] == 0.5 and out[1] == 1.5 and out[3] == 3.5
def test_fir_empty_rejected():
    try: G.FIRFilter([]); assert False
    except ValueError: pass
def test_throttle_rate_and_duration():
    t = G.Throttle(4.0); assert t.sample_rate() == 4.0 and t.process(SIG) == SIG and t.duration(SIG) == 1.0
def test_head_truncates_and_counts():
    h = G.Head(2); assert h.nitems() == 2 and h.process(SIG) == [1.0, 2.0] and h.passed() == 2
    h.reset(); assert h.passed() == 0
def test_sink_accumulates():
    s = G.VectorSink(); s.process([1.0, 2.0]); s.process([3.0]); assert s.data() == [1.0, 2.0, 3.0] and s.count() == 3
    s.clear(); assert s.data() == [] and s.count() == 0
def test_network_endpoint():
    e = G.NetworkEndpoint("127.0.0.1", 5000); assert e.host() == "127.0.0.1" and e.port() == 5000
    assert e.endpoint() == "tcp://127.0.0.1:5000" and e.describe() == {"endpoint": "tcp://127.0.0.1:5000", "kind": "guest contract", "claimed_converted": False}
def test_lowpass_taps_normalised():
    taps = G.lowpass_taps(1000.0, 8000.0, 5); assert len(taps) == 5 and abs(sum(taps) - 1.0) < 1e-9
def test_topblock_connections_and_names():
    tb = G.TopBlock("fg"); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("sink", G.VectorSink())
    tb.connect("src", "sink"); assert tb.name() == "fg" and tb.block_names() == ["src", "sink"] and tb.connections() == [("src", "sink")]
def test_topblock_run_gain_to_sink():
    tb = G.TopBlock(); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("gain", G.MultiplyConst(2.0)); tb.add_block("sink", G.VectorSink())
    tb.connect("src", "gain"); tb.connect("gain", "sink")
    out = tb.run("src", ["gain"], "sink"); assert out == [2.0, 4.0, 6.0, 8.0] and tb.block("sink").data() == [2.0, 4.0, 6.0, 8.0]
def test_topblock_run_ordered():
    tb = G.TopBlock(); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("sink", G.VectorSink())
    tb.run("src", [], "sink"); assert tb.run_ordered() is True and len(tb.run_stamps()) == 2
def test_topblock_lock_unlock():
    tb = G.TopBlock(); assert tb.is_locked() is False; tb.lock(); assert tb.is_locked() is True; tb.unlock(); assert tb.is_locked() is False
def test_topblock_locked_run_rejected():
    tb = G.TopBlock(); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("sink", G.VectorSink()); tb.lock()
    try: tb.run("src", [], "sink"); assert False
    except ValueError: pass
    finally: tb.unlock()
def test_flowgraph_fir_chain():
    tb = G.TopBlock(); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("fir", G.FIRFilter([1.0, 1.0])); tb.add_block("head", G.Head(3)); tb.add_block("sink", G.VectorSink())
    out = tb.run("src", ["fir", "head"], "sink"); assert out == [1.0, 3.0, 5.0]
def test_flowgraph_throttle_chain():
    tb = G.TopBlock(); tb.add_block("src", G.VectorSource(SIG)); tb.add_block("thr", G.Throttle(8000.0)); tb.add_block("sink", G.VectorSink())
    assert tb.run("src", ["thr"], "sink") == SIG
