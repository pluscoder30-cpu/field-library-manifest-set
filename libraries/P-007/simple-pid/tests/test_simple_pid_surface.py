import simplepidfield as P

def approx(a, b, tol=1e-12): return abs(a - b) <= tol

def test_proportional_only():
    pid = P.PID(1.0, 0, 0, setpoint=10, sample_time=None)
    assert approx(pid(0, dt=0.1), 10.0)
def test_integral_accumulates():
    pid = P.PID(0, 1.0, 0, setpoint=1, sample_time=None)
    pid(0, dt=1.0); out = pid(0, dt=1.0)
    assert approx(out, 2.0)
def test_derivative_on_measurement():
    pid = P.PID(0, 0, 1.0, setpoint=0, sample_time=None)
    pid(0, dt=1.0)
    assert approx(pid(1.0, dt=1.0), -1.0)
def test_derivative_on_error():
    pid = P.PID(0, 0, 1.0, setpoint=0, sample_time=None, differential_on_measurement=False)
    pid(0, dt=1.0)
    assert approx(pid(1.0, dt=1.0), -1.0)
def test_output_limits_clamp():
    pid = P.PID(10, 0, 0, setpoint=100, sample_time=None, output_limits=(0, 5))
    assert pid(0, dt=0.1) == 5
def test_integral_antiwindup_clamp():
    pid = P.PID(0, 100, 0, setpoint=1, sample_time=None, output_limits=(None, 3))
    pid(0, dt=1.0)
    assert approx(pid.components[1], 3.0)
def test_sample_time_gating():
    pid = P.PID(1, 0, 0, setpoint=1, sample_time=0.5)
    first = pid(0, dt=1.0)
    assert pid(0.5, dt=0.1) == first
def test_auto_mode_off_returns_last():
    pid = P.PID(1, 0, 0, setpoint=1, sample_time=None)
    out = pid(0, dt=0.1)
    pid.auto_mode = False
    assert pid(0.5, dt=0.1) == out
def test_set_auto_mode_with_last_output():
    pid = P.PID(0, 1, 0, setpoint=0, sample_time=None, auto_mode=False)
    pid.set_auto_mode(True, last_output=2.5)
    assert approx(pid.components[1], 2.5)
def test_tunings_property():
    pid = P.PID(1, 2, 3)
    assert pid.tunings == (1, 2, 3)
    pid.tunings = (4, 5, 6)
    assert pid.tunings == (4, 5, 6)
def test_components():
    pid = P.PID(1, 1, 0, setpoint=2, sample_time=None)
    pid(0, dt=0.5)
    p, i, d = pid.components
    assert approx(p, 2.0) and approx(i, 1.0) and approx(d, 0.0)
def test_reset():
    pid = P.PID(1, 1, 0, setpoint=2, sample_time=None)
    pid(0, dt=0.5); pid.reset()
    assert pid.components == (0, 0, 0)
def test_starting_output():
    pid = P.PID(0, 0, 0, setpoint=0, sample_time=None, starting_output=1.5)
    assert approx(pid.components[1], 1.5)
def test_proportional_on_measurement():
    pid = P.PID(1, 0, 0, setpoint=10, sample_time=None, proportional_on_measurement=True)
    pid(0, dt=0.1)
    assert approx(pid(1.0, dt=0.1), -1.0)
def test_error_map():
    pid = P.PID(1, 0, 0, setpoint=10, sample_time=None, error_map=lambda e: e / 2)
    assert approx(pid(0, dt=0.1), 5.0)
def test_negative_dt_rejected():
    pid = P.PID(1, 0, 0, sample_time=None)
    try: pid(0, dt=-1); assert False
    except ValueError: pass
def test_output_limits_validation():
    try: P.PID(output_limits=(5, 1)); assert False
    except ValueError: pass
def test_output_limits_setter_clamps_integral():
    pid = P.PID(0, 1, 0, setpoint=1, sample_time=None)
    pid(0, dt=10.0)
    pid.output_limits = (None, 4)
    assert approx(pid.components[1], 4.0)
def test_dt_none_proportional_path():
    pid = P.PID(2, 0, 0, setpoint=3, sample_time=None)
    assert approx(pid(1.0), 4.0)
def test_call_stamps_ordered():
    pid = P.PID(1, 0, 0, setpoint=1, sample_time=None)
    pid(0, dt=0.1)
    assert P.last_call_ordered() is True and len(P.last_call_stamps()) == 2
def test_repr_mentions_gains():
    r = repr(P.PID(1, 2, 3, setpoint=4))
    assert "Kp=1" in r and "setpoint=4" in r
