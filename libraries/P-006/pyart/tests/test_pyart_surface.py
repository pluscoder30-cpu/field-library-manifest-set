import math
import pyartfield as P

REFL = [[10.0, 20.0, 30.0, 40.0], [15.0, 25.0, 35.0, 45.0], [20.0, 30.0, 40.0, 50.0], [5.0, 15.0, 25.0, 35.0]]
VEL = [[-5.0, -2.0, 1.0, 4.0], [-4.0, -1.0, 2.0, 5.0], [-3.0, 0.0, 3.0, 6.0], [-6.0, -3.0, 0.0, 3.0]]
def radar():
    return P.Radar({"reflectivity": [list(r) for r in REFL], "velocity": [list(r) for r in VEL]},
                   [0.0, 90.0, 180.0, 270.0], [10.0, 10.0, 20.0, 20.0], [1000.0, 2000.0, 3000.0, 4000.0],
                   [0, 2], [1, 3], [10.0, 20.0])

def test_radar_shape_and_axes():
    r = radar(); assert r.nrays() == 4 and r.ngates() == 4 and r.nsweeps() == 2 and r.range_spacing() == 1000.0
    assert r.azimuth() == [0.0, 90.0, 180.0, 270.0] and r.range_m()[2] == 3000.0 and r.field_names() == ["reflectivity", "velocity"]
def test_radar_empty_rejected():
    try: P.Radar({}, [], [10.0], [1000.0], [0], [0], [10.0]); assert False
    except ValueError: pass
def test_sweep_range_and_fixed_angle():
    r = radar(); assert r.sweep_range(1) == (2, 3) and r.fixed_angle(0) == 10.0 and r.fixed_angle(1) == 20.0
def test_sweep_elevation():
    r = radar(); assert r.sweep_elevation(0) == 10.0 and r.sweep_elevation(1) == 20.0
def test_get_field_sweep_slice():
    r = radar(); d = r.get_field("reflectivity", sweep=1); assert d == REFL[2:] and r.get_field("velocity") == VEL
def test_add_and_set_field():
    r = radar(); r.add_field("width", [[1.0] * 4 for _ in range(4)]); assert r.field_names() == ["reflectivity", "velocity", "width"]
    r.set_field("width", [[2.0] * 4 for _ in range(4)]); assert r.field_mean("width") == 2.0
def test_field_mean_max_min_std():
    r = radar(); flat = [x for row in REFL for x in row]; m = sum(flat) / 16
    assert abs(r.field_mean("reflectivity") - m) < 1e-12 and r.field_max("reflectivity") == 50.0 and r.field_min("reflectivity") == 5.0
    assert abs(r.field_std("reflectivity") - math.sqrt(sum((x - m) ** 2 for x in flat) / 16)) < 1e-12
def test_field_mean_sweep():
    r = radar(); assert r.field_mean("reflectivity", sweep=0) == 27.5
def test_gate_quality():
    r = radar(); assert r.gate_quality("reflectivity", 30.0) == 8 / 16
def test_gate_filter_below():
    r = radar(); r.apply_gate_filter("reflectivity", min_value=20.0)
    d = r.get_field("reflectivity"); assert d[0][0] == -9999.0 and d[0][1] == 20.0 and d[3][0] == -9999.0
def test_gate_filter_above_and_fill():
    r = radar(); r.apply_gate_filter("velocity", max_value=3.0, fill=0.0)
    d = r.get_field("velocity"); assert d[0][3] == 0.0 and d[0][2] == 1.0
def test_filter_ordered():
    r = radar(); assert r.filter_ordered() is False
    r.apply_gate_filter("reflectivity", min_value=20.0); assert r.filter_ordered() is True and len(r.filter_stamps()) == 2
def test_creation_ordered():
    r = radar(); assert r.creation_ordered() is True and len(r.creation_stamps()) == 2
def test_sweeps_ordered():
    r = radar(); assert r.sweeps_ordered() is True and len(r.sweep_stamps()) >= 2
def test_linear_reflectivity():
    out = P.linear_reflectivity([0.0, 10.0, 20.0, 30.0]); assert out == [1.0, 10.0, 100.0, 1000.0]
def test_rain_rate():
    out = P.rain_rate_from_reflectivity([20.0], a=200.0, b=1.6)
    assert abs(out[0] - (100.0 / 200.0) ** (1.0 / 1.6)) < 1e-12 and P.rain_rate_from_reflectivity([30.0])[0] > out[0]
def test_attenuation_correction():
    assert P.attenuation_correction([10.0, 20.0, 30.0], 0.1) == [10.0, 21.0, 33.0]
def test_median_filter():
    assert P.median_filter([1.0, 100.0, 2.0, 3.0, 4.0], window=3) == [100.0, 2.0, 3.0, 3.0, 4.0] or P.median_filter([1.0, 100.0, 2.0, 3.0, 4.0], window=3)[1] == 2.0
def test_median_filter_bad_window():
    try: P.median_filter([1.0], window=2); assert False
    except ValueError: pass
def test_threshold_mask():
    assert P.threshold_mask([5.0, 15.0, 25.0], 10.0, 20.0) == [False, True, False]
def test_composite_reflectivity():
    assert P.composite_reflectivity(radar(), "reflectivity") == [20.0, 30.0, 40.0, 50.0]
def test_grid_nearest_on_axis():
    r = radar(); g = P.grid_nearest(r, "reflectivity", 0, [0.0, 1000.0], [1000.0, 0.0])
    assert len(g) == 2 and len(g[0]) == 2 and g[0][0] == 10.0
def test_grid_nearest_shape():
    r = radar(); g = P.grid_nearest(r, "velocity", 1, [0.0, -1000.0, 500.0], [0.0, -2000.0])
    assert len(g) == 2 and all(len(row) == 3 for row in g)
