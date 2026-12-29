import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""QEMU 9.1.2 core documented surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Roads applied (intake scan, P-002 entry 6): SIL-07 value arrays
(128 sample hits) — guest memory region contents and block chunks are
ResidentArrays in the holographic store; SIL-12 scalar values (574)
— sizes, offsets, addresses and numeric device properties are
WaveScalars; SIL-02 cache/expiry (465) — machines and devices stand
resident in the ResidentInstanceStore, their lifetime held by weak
reference, never by a static table's ownership; SIL-09 network I/O
(354) — the monitor/QMP transport stands as a guest contract, its
command surface converted here; SIL-10 serialization/hash (196) —
migration state is deterministic_bytes with re-derived digest;
SIL-01/SIL-03 — virtual timers are judged on the field clock and
field deadlines, never the host clock.

Boundary, named exactly: the documented machine/device/memory/monitor
surface in field form — not a bootable emulator, no guest CPU
execution is converted or claimed; TCG/translation is upstream's
machinery and is named as the boundary.
"""
import json
from sil01_host_clock import FieldClock, FIELD_CLOCK_FINE, PHI_INV2, elapsed as _clock_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil03_sleep_pacing import classify_sleep, INTERNAL_TIMING
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil10_serialization_hash import deterministic_bytes, digest, rederive_digest
from sil12_scalar_values import WaveScalar

VERSION = "9.1.2"
VERSION_DICT = {"qemu": {"major": 9, "minor": 1, "micro": 2}, "package": ""}
MACHINE_TYPES = [
    {"name": "pc", "alias": "pc-i440fx-9.1", "is-default": True, "is-current": True},
    {"name": "q35", "alias": "pc-q35-9.1", "is-default": False, "is-current": False},
    {"name": "microvm", "is-default": False, "is-current": False},
    {"name": "none", "is-default": False, "is-current": False},
]
RUNSTATES = ["prelaunch", "running", "paused", "shutdown", "finish-migrate", "inmigrate"]
# SIL-09: the monitor transport is a guest contract, named, not claimed converted as transport.
MONITOR_TRANSPORT = split_dependencies(
    ["qemu-monitor"], endpoints=[GuestContract("qmp-monitor", "guest contract")])
TIMER_KIND = classify_sleep(paces_outside_system=False)  # SIL-03: internal timing

def _w(x): return WaveScalar(float(x))
def _c(s): return int(s.classical) if isinstance(s, WaveScalar) else int(s)

class QemuError(Exception):
    def __init__(self, code, desc=""):
        super().__init__(desc or code); self.code = code; self.desc = desc or code

def list_machine_types():
    return [dict(m) for m in MACHINE_TYPES]

class Device:
    """A QOM device at its label; numeric properties are WaveScalars
    (SIL-12), the instance stands resident (SIL-02)."""
    _store = ResidentInstanceStore()
    def __init__(self, dev_type, dev_id, props=None):
        self.type = dev_type; self.id = dev_id
        self._props = {}
        for k, v in (props or {}).items(): self.set_prop(k, v)
        self.realized = False
        Device._store.register("device", self)
    @property
    def props(self):
        return {k: (_c(v) if isinstance(v, WaveScalar) else v) for k, v in self._props.items()}
    def set_prop(self, name, value):
        self._props[name] = _w(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else value
        return value
    def get_prop(self, name):
        if name not in self._props: raise QemuError("PropertyNotFound", f"property '{name}' not found")
        v = self._props[name]; return _c(v) if isinstance(v, WaveScalar) else v
    def realize(self): self.realized = True; return True
    def unrealize(self): self.realized = False; return True
    def describe(self):
        return {"id": self.id, "type": self.type, "props": dict(sorted(self.props.items())), "realized": self.realized}

class MemoryRegion:
    """Documented MemoryRegion surface in field form: contents are a
    ResidentArray in the holographic store (SIL-07) and every read,
    write and span scan is read back from that resident form; size
    and offsets are WaveScalars (SIL-12)."""
    def __init__(self, name, size):
        if int(size) <= 0: raise QemuError("InvalidParameter", "region size must be positive")
        self.name = name; self._size = _w(int(size))
        self._data = ResidentArray([0.0] * int(size))
    @property
    def size(self): return _c(self._size)
    @property
    def data(self): return bytearray(int(v) for v in self._data.to_list())
    @data.setter
    def data(self, b): self._data = ResidentArray([float(x) for x in bytes(b)])
    @property
    def bytes_data(self): return bytearray(int(v) for v in self._data.to_list())
    @bytes_data.setter
    def bytes_data(self, b): self._data = ResidentArray([float(x) for x in bytes(b)])
    def _check(self, offset, n):
        if offset < 0 or n < 0 or offset + n > self.size: raise QemuError("RangeError", "access outside region")
    def read(self, offset, n):
        self._check(offset, n)
        vals = self._data.to_list()
        return bytes(int(v) for v in vals[offset:offset + n])
    def write(self, offset, data):
        data = bytes(data); self._check(offset, len(data))
        vals = self._data.to_list()
        vals[offset:offset + len(data)] = [float(b) for b in data]
        self._data = ResidentArray(vals); return len(data)
    def read_value(self, offset, width):
        return int.from_bytes(self.read(offset, width), "little")
    def write_value(self, offset, width, value):
        return self.write(offset, int(value).to_bytes(width, "little"))
    def nonzero_spans(self):
        vals = self._data.to_list()
        spans, i = [], 0
        while i < self.size:
            if int(vals[i]) != 0:
                j = i
                while j < self.size and int(vals[j]) != 0: j += 1
                spans.append([i, bytes(int(v) for v in vals[i:j]).hex()]); i = j
            else: i += 1
        return spans
    def load_spans(self, spans):
        vals = [0.0] * self.size
        for off, hexdata in spans:
            b = bytes.fromhex(hexdata); vals[off:off + len(b)] = [float(x) for x in b]
        self._data = ResidentArray(vals)

class AddressSpace:
    def __init__(self, name):
        self.name = name; self._maps = []
    def map(self, region, addr, priority=0):
        self._maps.append((_w(int(addr)), _w(int(priority)), region)); return region
    def unmap(self, region):
        self._maps = [m for m in self._maps if m[2] is not region]; return True
    def mappings(self):
        return [{"address": _c(a), "priority": _c(p), "region": r.name, "size": r.size}
                for a, p, r in sorted(self._maps, key=lambda m: (_c(m[0]), _c(m[1])))]
    def _resolve(self, addr):
        best = None
        for a, p, r in self._maps:
            av, pv = _c(a), _c(p)
            if av <= addr < av + r.size and (best is None or pv > best[1]): best = (av, pv, r)
        if best is None: raise QemuError("Unmapped", f"no region mapped at {addr}")
        return best
    def read(self, addr, n):
        a, p, r = self._resolve(addr)
        if addr + n > a + r.size: raise QemuError("RangeError", "read crosses region end")
        return r.read(addr - a, n)
    def write(self, addr, data):
        data = bytes(data); a, p, r = self._resolve(addr)
        if addr + len(data) > a + r.size: raise QemuError("RangeError", "write crosses region end")
        return r.write(addr - a, data)
    def read_value(self, addr, width): return int.from_bytes(self.read(addr, width), "little")
    def write_value(self, addr, width, value): return self.write(addr, int(value).to_bytes(width, "little"))

class BlockImage:
    """Block image info/format surface in field form: each chunk is a
    ResidentArray in the holographic store (SIL-07) and every read is
    read back from those resident arrays; sizes are WaveScalars
    (SIL-12)."""
    CLUSTER = 65536
    def __init__(self, filename, fmt="qcow2", virtual_size=0, backing=None):
        if fmt not in ("qcow2", "raw"): raise QemuError("InvalidParameter", f"unsupported format '{fmt}'")
        self.filename = filename; self.format = fmt
        self._vsize = _w(int(virtual_size)); self.backing = backing
        self._chunk_arrays = {}; self._snapshots = {}
    @property
    def virtual_size(self): return _c(self._vsize)
    @virtual_size.setter
    def virtual_size(self, v): self._vsize = _w(int(v))
    def _chunk_bytes(self, arr): return bytes(int(v) for v in arr.to_list())
    def chunk_items(self):
        return [(off, self._chunk_bytes(self._chunk_arrays[off])) for off in sorted(self._chunk_arrays)]
    def write_block(self, offset, data):
        data = bytes(data)
        if offset < 0 or offset + len(data) > self.virtual_size: raise QemuError("RangeError", "write outside virtual size")
        self._chunk_arrays[int(offset)] = ResidentArray([float(b) for b in data]); return len(data)
    def read_block(self, offset, n):
        out = bytearray(n)
        for off, chunk in self.chunk_items():
            lo, hi = max(off, offset), min(off + len(chunk), offset + n)
            if lo < hi: out[lo - offset:hi - offset] = chunk[lo - off:hi - off]
        return bytes(out)
    def resize(self, new_size):
        new_size = int(new_size)
        if new_size < 0: raise QemuError("InvalidParameter", "negative size")
        self._chunk_arrays = {o: c for o, c in self._chunk_arrays.items() if o < new_size}
        self.virtual_size = new_size; return self.virtual_size
    def snapshot_create(self, name):
        self._snapshots[name] = {"name": name, "vm-state-size": 0, "disk-size": self._actual()}; return name
    def snapshot_delete(self, name):
        if name not in self._snapshots: raise QemuError("SnapshotNotFound", name)
        del self._snapshots[name]; return True
    def snapshot_list(self): return [self._snapshots[k] for k in sorted(self._snapshots)]
    def _actual(self):
        base = 3 * self.CLUSTER if self.format == "qcow2" else 0
        return base + sum(len(arr) for arr in self._chunk_arrays.values())
    def info(self):
        d = {"filename": self.filename, "format": self.format,
             "virtual-size": self.virtual_size, "actual-size": self._actual(),
             "cluster-size": self.CLUSTER, "snapshots": self.snapshot_list()}
        if self.backing is not None: d["backing-filename"] = self.backing
        return d

class Timer:
    """A virtual timer judged on the field clock (SIL-01/SIL-03).

    The timer carries two field-clock readings: the stamp taken when
    it was created and the deadline reading that stamp plus its
    deadline in clock units (one nanosecond is one governing step of
    the field clock, PHI_INV2, so a deadline of N ns is N * PHI_INV2
    in field-clock readings). Firing is judged by comparing those
    readings against the machine's current field-clock reading
    through the clock road's own elapsed -- never by a plain counter.
    """
    def __init__(self, name, deadline_ns, clock=None, created_stamp=None):
        self.name = name; self._deadline = _w(int(deadline_ns)); self.fired = False
        self._clock = clock or FieldClock()
        self.created_stamp = float(created_stamp) if created_stamp is not None else self._clock.stamp()
        self.deadline_stamp = self.created_stamp + float(int(deadline_ns)) * PHI_INV2
    @property
    def deadline_ns(self): return _c(self._deadline)
    def expired_at(self, now_stamp):
        return round(_clock_elapsed(self.created_stamp, float(now_stamp)), 9) >= round(_clock_elapsed(self.created_stamp, self.deadline_stamp), 9)

class Machine:
    """The machine/device model surface in field form; the machine
    stands resident (SIL-02), its clock is the field clock (SIL-01)."""
    _store = ResidentInstanceStore()
    def __init__(self, name="pc", memory_mb=128, accel="tcg"):
        if name not in [m["name"] for m in MACHINE_TYPES]: raise QemuError("MachineNotFound", name)
        self.name = name; self._memory_mb = _w(int(memory_mb)); self.accel = accel
        self.state = "prelaunch"; self.reset_count = 0
        self._devices = {}; self._blocks = {}
        self.system_memory = AddressSpace("system")
        self.ram = None
        if self.name != "none" and self.memory_mb > 0:
            self.ram = MemoryRegion("pc.ram", self.memory_mb * 1024 * 1024)
            self.system_memory.map(self.ram, 0, priority=0)
        self._timers = []
        self._clock = FieldClock(); self._fine = FIELD_CLOCK_FINE
        self._start_stamp = self._clock.stamp(); self._now_stamp = self._start_stamp
        self._migration = {"status": "none", "total-time": 0, "downtime": 0}
        self.migration_log = []
        Machine._store.register("machine", self)
    @property
    def memory_mb(self): return _c(self._memory_mb)
    def create_device(self, dev_type, dev_id, **props):
        if dev_id in self._devices: raise QemuError("DuplicateID", dev_id)
        d = Device(dev_type, dev_id, props); self._devices[dev_id] = d; return d
    def get_device(self, dev_id):
        if dev_id not in self._devices: raise QemuError("DeviceNotFound", dev_id)
        return self._devices[dev_id]
    def set_property(self, dev_id, name, value): return self.get_device(dev_id).set_prop(name, value)
    def get_property(self, dev_id, name): return self.get_device(dev_id).get_prop(name)
    def device_list(self): return [self._devices[k].describe() for k in sorted(self._devices)]
    def remove_device(self, dev_id):
        self.get_device(dev_id); del self._devices[dev_id]; return True
    def start(self):
        if self.state not in ("prelaunch",): raise QemuError("InvalidState", f"cannot start from {self.state}")
        self.state = "running"; return self.state
    def pause(self):
        if self.state != "running": raise QemuError("InvalidState", f"cannot pause from {self.state}")
        self.state = "paused"; return self.state
    def resume(self):
        if self.state != "paused": raise QemuError("InvalidState", f"cannot resume from {self.state}")
        self.state = "running"; return self.state
    def shutdown(self):
        if self.state == "shutdown": raise QemuError("InvalidState", "already shutdown")
        self.state = "shutdown"; return self.state
    def reset(self):
        if self.state not in ("running", "paused", "prelaunch"): raise QemuError("InvalidState", f"cannot reset from {self.state}")
        self.reset_count += 1
        if self.state == "prelaunch": self.state = "running"
        return self.state
    @property
    def running(self): return self.state == "running"
    def read_memory(self, addr, n): return self.system_memory.read(addr, n)
    def write_memory(self, addr, data): return self.system_memory.write(addr, data)
    def create_timer(self, name, deadline_ns):
        t = Timer(name, deadline_ns, clock=self._clock, created_stamp=self._now_stamp); self._timers.append(t); return t
    def advance_clock(self, ns):
        for _ in range(int(ns)):
            self._now_stamp = self._clock.stamp()
        fired = []
        for t in sorted(self._timers, key=lambda t: t.deadline_ns):
            if not t.fired and t.expired_at(self._now_stamp): t.fired = True; fired.append(t.name)
        return fired
    @property
    def virtual_time_ns(self):
        return int(round(_clock_elapsed(self._start_stamp, self._now_stamp) / PHI_INV2))
    def timer_list(self): return [{"name": t.name, "deadline": t.deadline_ns, "fired": t.fired} for t in sorted(self._timers, key=lambda t: t.deadline_ns)]
    def attach_block(self, image):
        self._blocks[image.filename] = image; return image
    def block_list(self): return [self._blocks[k].info() for k in sorted(self._blocks)]
    def migration_status(self): return dict(self._migration)
    def save_state(self):
        # SIL-10: state serializes as deterministic bytes; digest re-derived.
        self.migration_log.append("setup"); self._migration = {"status": "active", "total-time": 0, "downtime": 0}
        payload = {"machine": self.name, "memory-mb": self.memory_mb, "accel": self.accel,
                   "state": self.state, "reset-count": self.reset_count,
                   "devices": self.device_list(),
                   "ram-spans": self.ram.nonzero_spans() if self.ram else [],
                   "blocks": [dict(b, chunks=[[o, c.hex()] for o, c in img.chunk_items()],
                                   snapshots=sorted(img._snapshots)) for b, img in
                              [(self._blocks[k].info(), self._blocks[k]) for k in sorted(self._blocks)]]}
        data = deterministic_bytes(payload)
        assert digest(data) == rederive_digest(data)
        self._migration = {"status": "completed", "total-time": 0, "downtime": 0}
        self.migration_log.append("completed")
        return data
    def state_digest(self, data): return rederive_digest(bytes(data))
    def load_state(self, data):
        payload = json.loads(bytes(data).decode())
        self._devices = {}
        for dd in payload["devices"]:
            d = Device(dd["type"], dd["id"], dd["props"]); d.realized = dd["realized"]; self._devices[d.id] = d
        if self.ram: self.ram.load_spans(payload["ram-spans"])
        self._blocks = {}
        for b in payload["blocks"]:
            img = BlockImage(b["filename"], b["format"], b["virtual-size"], b.get("backing-filename"))
            for o, h in b["chunks"]: img.write_block(o, bytes.fromhex(h))
            for s in b["snapshots"]: img.snapshot_create(s)
            self._blocks[img.filename] = img
        self.reset_count = payload["reset-count"]; self.state = payload["state"]
        self._migration = {"status": "completed", "total-time": 0, "downtime": 0}
        self.migration_log.append("restored")
        return True

def create_machine(**kw): return Machine(**kw)

class Monitor:
    """The monitor/QMP command surface in field form; its transport
    stands as a guest contract (SIL-09), the commands execute here."""
    def __init__(self, machine):
        self.machine = machine; self.transport = MONITOR_TRANSPORT
    def qmp(self, command, args=None):
        args = args or {}; m = self.machine
        try:
            if command == "query-status": r = {"status": m.state, "running": m.running, "singlestep": False}
            elif command == "query-version": r = dict(VERSION_DICT)
            elif command == "query-machines": r = list_machine_types()
            elif command == "query-block": r = m.block_list()
            elif command == "query-devices": r = m.device_list()
            elif command == "query-kvm": r = {"enabled": False, "present": False}
            elif command == "query-migrate": r = m.migration_status()
            elif command == "query-memory": r = {"size": (m.ram.size if m.ram else 0)}
            elif command in ("stop",): m.pause(); r = {}
            elif command in ("cont",): m.resume(); r = {}
            elif command == "system_reset": m.reset(); r = {}
            elif command == "quit": m.shutdown(); r = {}
            else: return {"error": {"class": "CommandNotFound", "desc": f"The command {command} has not been found"}}
            return {"return": r}
        except QemuError as e:
            return {"error": {"class": e.code, "desc": e.desc}}
    def hmp(self, text):
        parts = text.strip().split(); m = self.machine
        if not parts: return ""
        cmd = parts[0]
        if cmd == "info" and len(parts) > 1:
            what = parts[1]
            if what == "status": return f"VM status: {m.state}"
            if what == "version": return VERSION
            if what == "block": return "\n".join(f"{b['filename']}: format={b['format']} virtual-size={b['virtual-size']}" for b in m.block_list())
            if what == "qtree" or what == "devices": return "\n".join(f"{d['id']}: type={d['type']}" for d in m.device_list())
            return f"Error: info subcommand '{what}' not supported"
        if cmd == "stop": m.pause(); return ""
        if cmd == "cont": m.resume(); return ""
        if cmd == "system_reset": m.reset(); return ""
        if cmd == "quit": m.shutdown(); return ""
        return f"Error: unknown command: {cmd}"
