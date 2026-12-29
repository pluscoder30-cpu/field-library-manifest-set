import math
import obspyfield as O

SR = 20.0
def sine(freq, n=20, amp=1.0): return [amp * math.sin(2 * math.pi * freq * t / SR) for t in range(n)]
def trace(freq=2, amp=1.0, station="STA", channel="BHZ", start=100.0):
    return O.Trace(sine(freq, amp=amp), sampling_rate=SR, starttime=O.FieldTime(start), network="XX", station=station, location="", channel=channel)

def test_fieldtime_arithmetic():
    a = O.FieldTime(100.0); b = a + 2.5
    assert b.timestamp() == 102.5 and (b - a) == 2.5 and b.is_after(a) and a < b
def test_trace_surface():
    t = trace(); s = t.stats()
    assert t.npts() == 20 and t.sampling_rate() == SR and s.station == "STA" and s.channel == "BHZ" and s.sampling_rate() == SR and s.npts() == 20
def test_trace_times_start_end():
    t = trace(); assert t.starttime().timestamp() == 100.0 and abs(t.endtime().timestamp() - (100.0 + 19 / SR)) < 1e-12
    assert abs(t.duration() - 19 / SR) < 1e-12 and t.times()[0] == 100.0 and abs(t.times()[4] - 100.2) < 1e-12
def test_trace_end_after_start_stamps():
    t = trace(); assert t.end_after_start() is True and len(t.creation_stamps()) == 2
def test_trace_mean_std_amplitude():
    t = trace(); assert abs(t.mean()) < 1e-9 and abs(t.std() - math.sqrt(0.5)) < 1e-9 and abs(t.max_amplitude() - 0.9510565162951535) < 1e-9
def test_trace_set_data_and_detrend():
    t = trace(); t.set_data([1.0, 2.0, 3.0, 4.0]); assert t.npts() == 4 and t.mean() == 2.5
    t.detrend(); assert abs(t.mean()) < 1e-12 and t.data()[0] == -1.5
def test_trace_empty_rejected():
    try: O.Trace([]); assert False
    except ValueError: pass
def test_taper_window_hann():
    w = O.taper_window(20, 0.25, "hann")
    assert w[0] == 0.0 and w[10] == 1.0 and abs(w[4] - (0.5 - 0.5 * math.cos(math.pi * 4 / 5))) < 1e-12 and w[-1] == 0.0
def test_taper_window_cosine_and_bounds():
    w = O.taper_window(10, 0.5, "cosine"); assert w[0] == 0.0 and abs(w[4] - math.sin(0.5 * math.pi * 4 / 5)) < 1e-12
    try: O.taper_window(10, 0.75); assert False
    except ValueError: pass
def test_trace_taper_applied():
    t = O.Trace([1.0] * 20, sampling_rate=SR, starttime=O.FieldTime(0.0)); t.taper(0.25)
    d = t.data(); assert d[0] == 0.0 and d[10] == 1.0 and d[-1] == 0.0
def test_bandpass_keeps_low_removes_high():
    out = O.bandpass_filter(sine(2), SR, 1.0, 3.0); assert abs(out[2] - 0.9510565162951535) < 1e-6
    out2 = O.bandpass_filter(sine(8), SR, 1.0, 3.0); assert all(abs(x) < 1e-6 for x in out2)
def test_lowpass_highpass_functions():
    lo = O.lowpass_filter(sine(8), SR, 3.0); assert all(abs(x) < 1e-6 for x in lo)
    hi = O.highpass_filter(sine(2), SR, 5.0); assert all(abs(x) < 1e-6 for x in hi)
    hi2 = O.highpass_filter(sine(8), SR, 5.0); assert abs(hi2[1] - math.sin(2 * math.pi * 8 / SR)) < 1e-6
def test_trace_filters():
    t = trace(freq=8); t.filter_bandpass(1.0, 3.0); assert all(abs(x) < 1e-6 for x in t.data())
    t2 = trace(freq=2); t2.filter_lowpass(3.0); assert abs(t2.data()[2] - 0.9510565162951535) < 1e-6
    t3 = trace(freq=2); t3.filter_highpass(5.0); assert all(abs(x) < 1e-6 for x in t3.data())
def test_trace_slice():
    t = trace().slice(O.FieldTime(100.25), O.FieldTime(100.5))
    assert t.npts() == 6 and t.starttime().timestamp() == 100.25
def test_spectrum_and_psd():
    freqs, amps = O.spectrum(sine(2), SR)
    assert freqs[2] == 2.0 and abs(amps[2] - 0.5) < 1e-6
    freqs2, p = O.psd(sine(2), SR); assert freqs2[2] == 2.0 and abs(p[2] - 5.0) < 1e-6
def test_dominant_frequency():
    assert O.dominant_frequency(sine(4), SR) == 4.0
def test_trace_spectrum_method():
    freqs, amps = trace(freq=4).spectrum(); assert freqs[4] == 4.0 and abs(amps[4] - 0.5) < 1e-6
def test_pick_onset():
    data = [0.0, 0.1, 0.2, 3.0, 0.5]; idx, t = O.pick_onset(data, SR, 1.0)
    assert idx == 3 and abs(t - 3 / SR) < 1e-12
    idx2, t2 = O.pick_onset(data, SR, 10.0); assert idx2 is None and t2 is None
def test_stream_surface():
    st = O.Stream([trace(station="A"), trace(station="B", start=105.0)])
    assert len(st) == 2 and st.count() == 2 and st.total_npts() == 40
    assert st.starttime() == 100.0 and abs(st.duration() - (105.0 + 19 / SR - 100.0)) < 1e-9
def test_stream_select_and_append():
    st = O.Stream([trace(station="A", channel="BHZ"), trace(station="B", channel="HHZ")])
    assert st.select(station="A").count() == 1 and st.select(channel="HHZ").traces()[0].stats().station == "B"
    st.append(trace(station="C")); assert st.count() == 3 and st.total_npts() == 60
def test_event_surface():
    ev = O.Event(O.FieldTime(100.0), magnitude=5.5, latitude=10.0, longitude=20.0, depth=33.0)
    assert ev.magnitude() == 5.5 and ev.latitude() == 10.0 and ev.longitude() == 20.0 and ev.depth() == 33.0
    assert ev.origin_ordered() is True and len(ev.origin_stamps()) == 2
def test_event_arrivals():
    ev = O.Event(O.FieldTime(100.0), magnitude=4.0)
    ev.add_arrival(O.Arrival("P", O.FieldTime(112.0), "STA"))
    ev.add_arrival(O.Arrival("S", O.FieldTime(125.0), "STA"))
    assert ev.arrival_delay(0) == 12.0 and ev.arrival_delays() == [12.0, 25.0]
    assert ev.arrivals_after_origin() is True and ev.latest_arrival_delay() == 25.0
    assert [a.phase for a in ev.arrivals()] == ["P", "S"]
def test_event_no_arrivals():
    ev = O.Event(O.FieldTime(0.0)); assert ev.arrivals() == [] and ev.arrivals_after_origin() is True and ev.latest_arrival_delay() == 0.0
