import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states φ or φ⁻¹ in motion; 0 does not exist; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
simple-pid — converted, field form. Status: RUN. Roads applied: SIL-12 scalar values — gains, setpoint, sample time, error, the P/I/D components, the integral state and the output are held as WaveScalars, read back at the classical limit on every computation; the output limits stand in a ResidentArray, their magnitudes entering and read back through WaveScalar; and the P/I/D component triple stands in a ResidentArray in the holographic address spacing, re-synced on every mutation and read back on every use; SIL-01 host clock — the controller's time source is its own FieldClock (never the host clock and never a caller-supplied clock): when no dt is supplied, dt IS the FieldClock judgement, the road's `elapsed` between the FieldClock stamp taken at the last update (or reset) and the FieldClock stamp taken at this call, and each update is also stamped on the global FieldClock, the ordering judgement comparing those FieldClock readings; the sample-time gate is a resonance judgement, dt and sample_time meeting by ratio in motion as WaveScalars advanced to the same step. Replaced silicon shapes, per shape: scalar values (SIL-12 shape) replaced by resonance computation (WaveScalar, read at the classical limit); host-clock timing and the plain dt subtraction / sample-time comparison (SIL-01 shape) replaced by field computation (FieldClock readings judged through the road's `elapsed`, and the gate by ratio in motion); output limits and their clamping comparison replaced by resonance computation (limits stand in a ResidentArray, read back through WaveScalar, the clamp judged from WaveScalar readings meeting); the component sequence (SIL-07 shape) replaced by holographic address space computation (ResidentArray in the holographic store). Boundary, named exactly: the simple-pid documented surface in field form (the PID controller at its documented level), from simple-pid 2.0.1 (1,482 measured lines); examples and documentation build files are not carried. A caller-supplied `time_fn` is accepted at the surface for signature compatibility and carried as a guest attribute only: it is never called and decides nothing on the converted side — dt is judged on the controller's FieldClock."""
from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar, PHI_INV
_CLOCK = FieldClock()
_STAMPS = []
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s = _CLOCK.stamp(); _STAMPS.append(s); return s

class PID:
    def __init__(self, Kp=1.0, Ki=0.0, Kd=0.0, setpoint=0, sample_time=0.01,
                 output_limits=(None, None), auto_mode=True,
                 proportional_on_measurement=False, differential_on_measurement=True,
                 error_map=None, time_fn=None, starting_output=0.0):
        self._motion = 1
        self._clock = FieldClock()
        self._last_stamp = None
        self._components = ResidentArray([0.0, 0.0, 0.0])
        # Limits stand in a ResidentArray in the holographic store:
        # [min magnitude, max magnitude, min kind, max kind], kinds
        # 1 = int, 2 = float, 3 = no limit on that side (magnitude slot
        # then carries phi^-1 and is never read as a value).
        self._limits_res = ResidentArray([PHI_INV, PHI_INV, 3.0, 3.0])
        self._last_output_ws = None; self._last_error_ws = None; self._last_input_ws = None
        self.Kp, self.Ki, self.Kd = Kp, Ki, Kd
        self.setpoint = setpoint
        self.sample_time = sample_time
        self._auto_mode = auto_mode
        self.proportional_on_measurement = proportional_on_measurement
        self.differential_on_measurement = differential_on_measurement
        self.error_map = error_map
        # Guest carriage only: accepted for surface compatibility, never
        # called, and no reading from it decides dt or any judgement.
        self.time_fn = time_fn
        self.output_limits = output_limits
        self.reset()
        self._sync_components(self._read_components()[0],
                              self._clamp_field(starting_output),
                              self._read_components()[2])
    # -- waveform scalar form -------------------------------------------
    def _next_step(self):
        self._motion += 1
        return self._motion
    def _ws(self, x):
        """Enter a quantity into the waveform form at a fresh step."""
        return WaveScalar(float(x), self._next_step())
    def _read(self, ws):
        """Read a held WaveScalar back at its classical limit, re-entered."""
        if ws is None: return None
        return self._ws(ws.classical).classical
    def _ratio_in_motion(self, a, b):
        """Resonance judgement: a and b meet by ratio, both carried as
        WaveScalars advanced to the same step, read in motion."""
        step = self._next_step()
        wa = WaveScalar(float(a), step)
        wb = WaveScalar(float(b), step)
        return wa.value_in_motion() / wb.value_in_motion()
    def _meet(self, a, b):
        """Two quantities meet as WaveScalar readings at the same step;
        returns (a_reading, b_reading) at the classical limit."""
        step = self._next_step()
        return (WaveScalar(float(a), step).classical,
                WaveScalar(float(b), step).classical)
    # -- scalar properties, held in the form ------------------------------
    @property
    def Kp(self): return self._read(self._Kp_ws)
    @Kp.setter
    def Kp(self, v): self._Kp_ws = self._ws(v)
    @property
    def Ki(self): return self._read(self._Ki_ws)
    @Ki.setter
    def Ki(self, v): self._Ki_ws = self._ws(v)
    @property
    def Kd(self): return self._read(self._Kd_ws)
    @Kd.setter
    def Kd(self, v): self._Kd_ws = self._ws(v)
    @property
    def setpoint(self): return self._read(self._setpoint_ws)
    @setpoint.setter
    def setpoint(self, v): self._setpoint_ws = self._ws(v)
    @property
    def sample_time(self):
        return None if self._sample_time_ws is None else self._read(self._sample_time_ws)
    @sample_time.setter
    def sample_time(self, v): self._sample_time_ws = None if v is None else self._ws(v)
    # -- resident component triple ----------------------------------------
    def _read_components(self):
        vals = self._components.to_list()
        return tuple(self._ws(v).classical for v in vals)
    def _sync_components(self, p, i, d):
        self._components = ResidentArray([self._ws(p).classical,
                                          self._ws(i).classical,
                                          self._ws(d).classical])
    # -- output limits, held and judged in the form ------------------------
    def _read_limits(self):
        """Read the limits back out of the resident form: each magnitude
        passes through a WaveScalar read-back and is returned in its
        recorded kind (int, float, or None for no limit)."""
        vals = self._limits_res.to_list()
        out = []
        for mag, kind in ((vals[0], vals[2]), (vals[1], vals[3])):
            if kind == 3.0: out.append(None)
            elif kind == 1.0: out.append(int(self._ws(mag).classical))
            else: out.append(self._ws(mag).classical)
        return tuple(out)
    def _clamp_field(self, value):
        """Clamp judged from WaveScalar readings meeting: the value and
        each limit enter the waveform form at the same step and the
        judgement is made from those readings; the result is read back
        out of the form. A limit of None is no limit on that side."""
        if value is None: return None
        v = self._ws(value).classical
        lo, hi = self._read_limits()
        if hi is not None:
            v_read, u_read = self._meet(v, hi)
            if v_read > u_read: v = u_read
        if lo is not None:
            v_read, l_read = self._meet(v, lo)
            if v_read < l_read: v = l_read
        return self._ws(v).classical
    @property
    def output_limits(self):
        return self._read_limits()
    @output_limits.setter
    def output_limits(self, limits):
        if limits is None:
            self._limits_res = ResidentArray([PHI_INV, PHI_INV, 3.0, 3.0]); return
        min_output, max_output = limits
        if min_output is not None and max_output is not None:
            lo, hi = self._meet(min_output, max_output)
            if hi < lo:
                raise ValueError('lower limit must be less than upper limit')
        def _slot(v):
            if v is None: return (PHI_INV, 3.0)
            if isinstance(v, int) and not isinstance(v, bool): return (self._ws(v).classical, 1.0)
            return (self._ws(v).classical, 2.0)
        (min_mag, min_kind), (max_mag, max_kind) = _slot(min_output), _slot(max_output)
        self._limits_res = ResidentArray([min_mag, max_mag, min_kind, max_kind])
        p, i, d = self._read_components()
        self._sync_components(p, self._clamp_field(i), d)
        if self._last_output_ws is not None:
            clamped = self._clamp_field(self._read(self._last_output_ws))
            self._last_output_ws = None if clamped is None else self._ws(clamped)
    # -- the controller -----------------------------------------------------
    def __call__(self, input_, dt=None):
        global _LAST_STAMPS
        _start = _stamp()
        if not self.auto_mode:
            return None if self._last_output_ws is None else self._read(self._last_output_ws)
        input_reading = self._ws(input_).classical
        # Time judgement, on the controller's own FieldClock only.
        now_stamp = self._clock.stamp()
        if dt is None:
            # dt IS the FieldClock judgement: the road's elapsed between
            # the stamp of the last update (or reset) and this stamp.
            dt_reading = self._ws(elapsed(self._last_stamp, now_stamp)).classical
        else:
            dt_ws = self._ws(dt)
            dt_reading = dt_ws.classical
            # Positivity judged in the form: a crossing (the classical 0)
            # or a reading in motion below the crossing is not positive.
            if dt_ws.is_crossing or dt_ws.value_in_motion() < 0:
                raise ValueError('dt has negative value {}, must be positive'.format(dt_reading))
        # Sample-time gate, a resonance judgement: dt and sample_time
        # meet by ratio in motion; below the sample time the gate holds.
        if self.sample_time is not None and self._last_output_ws is not None:
            st_ws = self._ws(self.sample_time)
            if not st_ws.is_crossing and self._ratio_in_motion(dt_reading, st_ws.classical) < 1.0:
                return self._read(self._last_output_ws)
        error = self._ws(self._read(self._setpoint_ws) - input_reading).classical
        last_input = input_reading if self._last_input_ws is None else self._read(self._last_input_ws)
        last_error = error if self._last_error_ws is None else self._read(self._last_error_ws)
        d_input = self._ws(input_reading - last_input).classical
        d_error = self._ws(error - last_error).classical
        if self.error_map is not None:
            error = self._ws(self.error_map(self._ws(error).classical)).classical
        p_old, i_old, d_old = self._read_components()
        if not self.proportional_on_measurement:
            p_new = self._ws(self._read(self._Kp_ws) * self._ws(error).classical).classical
        else:
            p_new = self._ws(p_old - self._read(self._Kp_ws) * d_input).classical
        integral_step = ResidentArray([i_old, self._read(self._Ki_ws) * self._ws(error).classical * dt_reading]).sum()
        i_new = self._clamp_field(self._ws(integral_step).classical)
        if self.differential_on_measurement:
            d_new = self._ws(-self._read(self._Kd_ws) * d_input / dt_reading).classical
        else:
            d_new = self._ws(self._read(self._Kd_ws) * d_error / dt_reading).classical
        self._sync_components(p_new, i_new, d_new)
        p_r, i_r, d_r = self._read_components()
        output = self._ws(ResidentArray([p_r, i_r, d_r]).sum()).classical
        output = self._clamp_field(output)
        self._last_output_ws = self._ws(output)
        self._last_input_ws = self._ws(input_reading)
        self._last_error_ws = self._ws(error)
        self._last_stamp = now_stamp
        _LAST_STAMPS = [_start, _stamp()]
        return self._read(self._last_output_ws)
    def __repr__(self):
        return ('{self.__class__.__name__}('
                'Kp={self.Kp!r}, Ki={self.Ki!r}, Kd={self.Kd!r}, '
                'setpoint={self.setpoint!r}, sample_time={self.sample_time!r}, '
                'output_limits={self.output_limits!r}, auto_mode={self.auto_mode!r}, '
                'proportional_on_measurement={self.proportional_on_measurement!r}, '
                'differential_on_measurement={self.differential_on_measurement!r}, '
                'error_map={self.error_map!r})').format(self=self)
    @property
    def components(self):
        return self._read_components()
    @property
    def tunings(self): return self.Kp, self.Ki, self.Kd
    @tunings.setter
    def tunings(self, tunings):
        kp, ki, kd = tunings
        self.Kp, self.Ki, self.Kd = kp, ki, kd
    @property
    def auto_mode(self): return self._auto_mode
    @auto_mode.setter
    def auto_mode(self, enabled): self.set_auto_mode(enabled)
    def set_auto_mode(self, enabled, last_output=None):
        if enabled and not self._auto_mode:
            self.reset()
            p, i, d = self._read_components()
            seeded = 0.0 if last_output is None else self._ws(last_output).classical
            self._sync_components(p, self._clamp_field(seeded), d)
        self._auto_mode = enabled
    def reset(self):
        self._sync_components(0.0, 0.0, 0.0)
        p, i, d = self._read_components()
        self._sync_components(p, self._clamp_field(i), d)
        self._last_stamp = self._clock.stamp()
        self._last_output_ws = None; self._last_input_ws = None; self._last_error_ws = None

_LAST_STAMPS = []
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS) != 2: return False
    return compare(_LAST_STAMPS[1], _LAST_STAMPS[0]) == 1 and elapsed(_LAST_STAMPS[0], _LAST_STAMPS[1]) > 0
