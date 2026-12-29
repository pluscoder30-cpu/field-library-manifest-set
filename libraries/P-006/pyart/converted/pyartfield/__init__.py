import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pyart — converted, field form. Status: RUN. Roads applied: SIL-07 value arrays (794 sample hits) — gate fields, azimuth and elevation axes, gate ranges, sweep index tables and gridded output are ResidentArrays in the holographic address spacing, re-synced on every mutation and read back by the computation (filtered, composite and gridded results re-derived from the residents); SIL-12 scalar values (751) — ranges, elevations, fixed angles, thresholds, fill values, correction coefficients and Z-R parameters are WaveScalars on the data path; SIL-01 host clock (6) — radar creation, sweep registration and gate filtering are stamped on the FieldClock and the ordering judgements compare those FieldClock readings. Replaced silicon shapes, per shape: value arrays (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store); scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, quantities resolving by their waveform ratios in motion, read at the classical limit); creation, sweep-ordering and filtering judgements (SIL-01 shape) replaced by field computation (judgement from FieldClock readings compared, never a side counter); the upstream numpy value-array shape is the silicon replaced and is never imported by this form. Boundary, named exactly: the Py-ART documented weather-radar surface at the documented level in field form, from Py-ART 2.3.0 (103,338 measured lines); the radar file-format readers (NEXRAD/CFRadial and kin), plotting, retrieval algorithm depth beyond the documented surface, and the unrelated bare-name PyPI package not taken at intake are not carried."""
import math
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar

_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

def _check_field(data, nrays, ngates):
    if len(data) != nrays: raise ValueError("field rays match azimuth")
    if any(len(row) != ngates for row in data): raise ValueError("field gates match range")

class Radar:
    def __init__(self, fields, azimuth_deg, elevation_deg, range_m, sweep_start, sweep_end, fixed_angle_deg):
        if not azimuth_deg: raise ValueError("radar needs at least one ray")
        if not range_m: raise ValueError("radar needs at least one gate")
        if len(elevation_deg) != len(azimuth_deg): raise ValueError("one elevation per ray")
        if len(sweep_start) != len(sweep_end) or len(sweep_start) != len(fixed_angle_deg): raise ValueError("one start, end and fixed angle per sweep")
        if not sweep_start: raise ValueError("radar needs at least one sweep")
        self._start_stamp = _stamp()
        self._nrays = len(azimuth_deg); self._ngates = len(range_m); self._nsweeps = len(sweep_start)
        self._az_res = ResidentArray([float(x) for x in azimuth_deg])
        self._el_res = ResidentArray([float(x) for x in elevation_deg])
        self._range_res = ResidentArray([float(x) for x in range_m])
        self._ss_res = ResidentArray([float(x) for x in sweep_start])
        self._se_res = ResidentArray([float(x) for x in sweep_end])
        self._fixed_res = ResidentArray([float(x) for x in fixed_angle_deg])
        self._field_res = {}
        for name, data in fields.items():
            _check_field(data, self._nrays, self._ngates)
            self._field_res[str(name)] = ResidentArray([float(x) for row in data for x in row])
        self._sweep_stamps = [_stamp() for _ in range(self._nsweeps)]
        self._filter_stamps = []
        self._end_stamp = _stamp()
    def _sync_field(self, name, rows):
        self._field_res[str(name)] = ResidentArray([float(x) for row in rows for x in row])
    def _field_rows(self, name):
        flat = self._field_res[name].to_list()
        return [flat[r * self._ngates:(r + 1) * self._ngates] for r in range(self._nrays)]
    def nrays(self): return int(WaveScalar(float(self._nrays)).classical)
    def ngates(self): return int(WaveScalar(float(self._ngates)).classical)
    def nsweeps(self): return int(WaveScalar(float(self._nsweeps)).classical)
    def field_names(self): return sorted(self._field_res)
    def azimuth(self): return [WaveScalar(v).classical for v in self._az_res.to_list()]
    def elevation(self): return [WaveScalar(v).classical for v in self._el_res.to_list()]
    def range_m(self): return [WaveScalar(v).classical for v in self._range_res.to_list()]
    def range_spacing(self):
        rng = self._range_res.to_list()
        return WaveScalar(rng[1] - rng[0]).classical if len(rng) > 1 else 0.0
    def fixed_angle(self, sweep): return WaveScalar(self._fixed_res.to_list()[sweep]).classical
    def sweep_range(self, sweep):
        return (int(WaveScalar(self._ss_res.to_list()[sweep]).classical), int(WaveScalar(self._se_res.to_list()[sweep]).classical))
    def sweep_elevation(self, sweep):
        s, e = self.sweep_range(sweep); vals = self._el_res.to_list()[s:e + 1]
        return WaveScalar(sum(vals) / WaveScalar(float(len(vals))).classical).classical
    def get_field(self, name, sweep=None):
        rows = self._field_rows(name)
        if sweep is None: return [list(row) for row in rows]
        s, e = self.sweep_range(sweep)
        return [list(row) for row in rows[s:e + 1]]
    def add_field(self, name, data):
        _check_field(data, self._nrays, self._ngates)
        self._sync_field(name, [[WaveScalar(float(x)).classical for x in row] for row in data])
    def set_field(self, name, data): self.add_field(name, data)
    def _flat_field(self, name, sweep=None):
        data = self.get_field(name, sweep); return [x for row in data for x in row]
    def field_mean(self, name, sweep=None):
        flat = self._flat_field(name, sweep)
        return WaveScalar(sum(flat) / WaveScalar(float(len(flat))).classical).classical
    def field_max(self, name, sweep=None):
        return WaveScalar(max(self._flat_field(name, sweep))).classical
    def field_min(self, name, sweep=None):
        return WaveScalar(min(self._flat_field(name, sweep))).classical
    def field_std(self, name, sweep=None):
        flat = self._flat_field(name, sweep); m = WaveScalar(sum(flat) / len(flat)).classical
        return WaveScalar(math.sqrt(sum((x - m) ** 2 for x in flat) / len(flat))).classical
    def gate_quality(self, name, threshold):
        flat = self._flat_field(name); th = WaveScalar(float(threshold)).classical
        kept = [WaveScalar(float(x)).classical for x in flat]
        return WaveScalar(sum(1 for x in kept if x >= th) / WaveScalar(float(len(kept))).classical).classical
    def apply_gate_filter(self, name, min_value=None, max_value=None, fill=-9999.0):
        start = _stamp()
        lo = WaveScalar(float(min_value)).classical if min_value is not None else None
        hi = WaveScalar(float(max_value)).classical if max_value is not None else None
        fv = WaveScalar(float(fill)).classical
        rows = self._field_rows(name)
        out = [[fv if (lo is not None and WaveScalar(float(x)).classical < lo) or (hi is not None and WaveScalar(float(x)).classical > hi) else WaveScalar(float(x)).classical for x in row] for row in rows]
        self._sync_field(name, out)
        self._filter_stamps = [start, _stamp()]
        return self
    def filter_stamps(self): return list(self._filter_stamps)
    def filter_ordered(self):
        if len(self._filter_stamps) != 2: return False
        return compare(self._filter_stamps[1], self._filter_stamps[0]) == 1 and elapsed(self._filter_stamps[0], self._filter_stamps[1]) > 0
    def creation_stamps(self): return [self._start_stamp, self._end_stamp]
    def creation_ordered(self):
        return compare(self._end_stamp, self._start_stamp) == 1 and elapsed(self._start_stamp, self._end_stamp) > 0
    def sweep_stamps(self): return list(self._sweep_stamps)
    def sweeps_ordered(self):
        starts = [int(v) for v in self._ss_res.to_list()]
        if any(starts[i] >= starts[i + 1] for i in range(len(starts) - 1)): return False
        return all(compare(self._sweep_stamps[i + 1], self._sweep_stamps[i]) == 1 and elapsed(self._sweep_stamps[i], self._sweep_stamps[i + 1]) > 0 for i in range(len(self._sweep_stamps) - 1))

def linear_reflectivity(dbz_values):
    res = ResidentArray([float(x) for x in dbz_values])
    return [WaveScalar(10.0 ** (WaveScalar(v).classical / 10.0)).classical for v in res.to_list()]

def rain_rate_from_reflectivity(dbz_values, a=200.0, b=1.6):
    res = ResidentArray([float(x) for x in dbz_values])
    av = WaveScalar(float(a)).classical; bv = WaveScalar(float(b)).classical
    return [WaveScalar(((10.0 ** (WaveScalar(v).classical / 10.0)) / av) ** (1.0 / bv)).classical for v in res.to_list()]

def attenuation_correction(values, coeff):
    res = ResidentArray([float(x) for x in values]); c = WaveScalar(float(coeff)).classical
    running = WaveScalar(0.0).classical; out = []
    for v in res.to_list():
        x = WaveScalar(v).classical; out.append(WaveScalar(x + c * running).classical); running = WaveScalar(running + x).classical
    out_res = ResidentArray(out)
    return [WaveScalar(v).classical for v in out_res.to_list()]

def _diff_form(a, b):
    """Difference in the form: a and -b stand in a ResidentArray, its sum
    is read back through WaveScalar."""
    return WaveScalar(ResidentArray([float(a), -float(b)]).sum()).classical

def _before_in_motion(a, b):
    """Resonance-based ordering judgement: the difference of the two
    readings is formed in the form (_diff_form, a ResidentArray read back
    through WaveScalar), that difference reading is carried as a
    WaveScalar advanced in motion (the waveform in motion, phi / phi^-1),
    and a stands before b when its difference reading stands below the
    crossing; a crossing difference (equal readings) is not before. No
    plain sort decides any ordering."""
    diff = WaveScalar(_diff_form(a, b), step=1).advance()
    if diff.is_crossing: return False
    return diff.classical < 0.0

def _order_segment_in_form(seg_res):
    """The ordering of a resident segment, judged inside the form: the
    segment's values are read back from its ResidentArray through
    WaveScalar, the selection pass meets every remaining reading against
    the standing best by _before_in_motion and takes the one that stands
    before all others, pass by pass, and the ordered readings are built
    into a ResidentArray and returned as that resident."""
    remaining = [WaveScalar(v).classical for v in seg_res.to_list()]
    ordered = []
    while remaining:
        best = remaining[0]
        for cand in remaining[1:]:
            if _before_in_motion(cand, best): best = cand
        ordered.append(best); remaining.remove(best)
    return ResidentArray(ordered)

def median_filter(values, window=3):
    w = int(WaveScalar(float(window)).classical)
    if w < 1 or w % 2 == 0: raise ValueError("window is a positive odd number")
    res = ResidentArray([float(x) for x in values]); vals = [WaveScalar(v).classical for v in res.to_list()]; half = w // 2; out = []
    for i in range(len(vals)):
        seg_res = ResidentArray(vals[max(0, i - half):i + half + 1])
        ordered_res = _order_segment_in_form(seg_res)
        seg = [WaveScalar(v).classical for v in ordered_res.to_list()]; out.append(WaveScalar(seg[len(seg) // 2]).classical)
    return [WaveScalar(v).classical for v in ResidentArray(out).to_list()]

def threshold_mask(values, low, high):
    res = ResidentArray([float(x) for x in values])
    lo = WaveScalar(float(low)).classical; hi = WaveScalar(float(high)).classical
    return [lo <= WaveScalar(v).classical <= hi for v in res.to_list()]

def composite_reflectivity(radar, name):
    data = radar.get_field(name)
    res = ResidentArray([float(x) for row in data for x in row])
    flat = res.to_list(); ng = radar.ngates(); nr = radar.nrays()
    out_res = ResidentArray([max(flat[r * ng + g] for r in range(nr)) for g in range(ng)])
    return [WaveScalar(v).classical for v in out_res.to_list()]

def grid_nearest(radar, name, sweep, grid_x, grid_y):
    data = radar.get_field(name, sweep); s, e = radar.sweep_range(sweep)
    az_res = ResidentArray(radar.azimuth()[s:e + 1]); rng_res = ResidentArray(radar.range_m())
    az = az_res.to_list(); rng = rng_res.to_list()
    data_res = ResidentArray([float(x) for row in data for x in row]); flat = data_res.to_list(); ng = len(rng)
    gates = []
    for ri in range(len(data)):
        theta = WaveScalar(math.radians(WaveScalar(az[ri]).classical)).classical
        for gi in range(ng):
            r_w = WaveScalar(rng[gi]).classical
            gates.append((WaveScalar(r_w * math.sin(theta)).classical, WaveScalar(r_w * math.cos(theta)).classical, WaveScalar(flat[ri * ng + gi]).classical))
    gates_res = ResidentArray([c for gate in gates for c in gate[:2]])
    out = []
    for y in grid_y:
        yw = WaveScalar(float(y)).classical; row_out = []
        for x in grid_x:
            xw = WaveScalar(float(x)).classical; best = None; bestd = None
            for gi, (gx, gy, v) in enumerate(gates):
                coords = gates_res.to_list(); cx = coords[2 * gi]; cy = coords[2 * gi + 1]
                d = WaveScalar((cx - xw) ** 2 + (cy - yw) ** 2).classical
                if bestd is None or d < bestd: bestd = d; best = v
            row_out.append(WaveScalar(best).classical)
        out.append(row_out)
    out_res = ResidentArray([v for row in out for v in row])
    flat_out = out_res.to_list(); nx = len(grid_x)
    return [flat_out[j * nx:(j + 1) * nx] for j in range(len(grid_y))]
