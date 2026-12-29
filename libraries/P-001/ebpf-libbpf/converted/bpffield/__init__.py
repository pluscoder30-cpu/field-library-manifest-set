
import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))

"""libbpf documented userspace surface — converted, field form.

The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase (pathlib only).

Boundary, at full strength: the kernel/BPF execution side is the
host's. The converted surface is libbpf's userspace surface only —
object open/load at its label, maps as resident-store operations,
and the program attach surface named at its boundary.
Roads applied (intake scan, P-001): SIL-07 value arrays (432 hits) —
map keys/values are ResidentArrays in the holographic store; SIL-09
network/host I/O (362) — the kernel side stands as a guest contract;
SIL-12 scalar values (242) — fds and sizes carried as WaveScalars;
SIL-02 cache/expiry — map entries live in the resident store
(ResidentInstanceStore registration, FieldCache residence); SIL-10
serialization/hash — key identity is the re-derived sha256 digest of
the key bytes, never a trusted stored hash.
"""
from sil02_cache_expiry import FIELD_STORE, FieldCache
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil10_serialization_hash import digest, rederive_digest
from sil12_scalar_values import WaveScalar

BPF_MAP_TYPE_HASH = 1
BPF_MAP_TYPE_ARRAY = 2
BPF_ANY = 0
BPF_NOEXIST = 1
BPF_EXIST = 2
KERNEL_BOUNDARY = "the kernel/BPF execution side is the host's; the converted surface is the libbpf userspace surface only"
GUEST_ENDPOINTS = split_dependencies(
    ["libbpf-userspace"], endpoints=[GuestContract("host-kernel-bpf", "guest contract")])

class BpfMap:
    """A map held resident: entries in the holographic store (SIL-02/07)."""
    def __init__(self, spec, fd):
        self.name = spec["name"]; self.type = spec.get("type", BPF_MAP_TYPE_HASH)
        self.key_size = spec["key_size"]; self.value_size = spec["value_size"]
        self.max_entries = spec["max_entries"]
        self._fd = WaveScalar(fd)                     # SIL-12
        self._entries = FieldCache()                  # SIL-02 residence
        self._order = []
        FIELD_STORE.register("bpf_map", self)
    @property
    def fd(self): return int(self._fd.classical)
    def _key_id(self, key):
        return rederive_digest(bytes(key))            # SIL-10: re-derived, never trusted
    def _check(self, key, value=None):
        if len(key) != self.key_size: raise ValueError("key size mismatch")
        if value is not None and len(value) != self.value_size: raise ValueError("value size mismatch")
    def lookup(self, key):
        self._check(key)
        try:
            arr = self._entries[self._key_id(key)]
        except KeyError:
            return None
        return bytes(int(v) for v in arr.to_list())
    def update(self, key, value, flags=BPF_ANY):
        self._check(key, value); key = bytes(key); kid = self._key_id(key)
        present = kid in self._entries
        if flags == BPF_NOEXIST and present: raise FileExistsError(key)
        if flags == BPF_EXIST and not present: raise KeyError(key)
        if not present and len(self._order) >= self.max_entries:
            raise OverflowError("map full")
        self._entries[kid] = ResidentArray([float(b) for b in value], dtype="uint8")
        if not present: self._order.append(key)
        return 0
    def delete(self, key):
        self._check(key); key = bytes(key); kid = self._key_id(key)
        if kid not in self._entries: raise KeyError(key)
        del self._entries._cache[kid]; self._entries._times.pop(kid, None)
        self._order.remove(key); return 0
    def get_next_key(self, key):
        keys = sorted(self._order)
        if key is None: return keys[0] if keys else None
        nxt = [k for k in keys if k > bytes(key)]
        return nxt[0] if nxt else None
    def count(self): return len(self._order)

class BpfProgram:
    def __init__(self, spec, fd):
        self.name = spec["name"]; self.sec = spec.get("sec", "")
        self._fd = WaveScalar(fd); self.attached = None
    @property
    def fd(self): return int(self._fd.classical)
    def attach(self, target):
        """Userspace attach surface, named at its boundary: the kernel
        execution side is the host's (KERNEL_BOUNDARY)."""
        link = BpfLink(self, target); self.attached = link; return link

class BpfLink:
    boundary = KERNEL_BOUNDARY
    def __init__(self, prog, target):
        self.prog = prog; self.target = target; self.destroyed = False
    def destroy(self): self.destroyed = True; return 0

class BpfObject:
    """bpf_object at its documented userspace surface, in field form."""
    boundary = KERNEL_BOUNDARY
    def __init__(self, spec):
        self.name = spec.get("name", "obj")
        self._spec = spec; self.loaded = False
        self.maps = {}; self.programs = {}
        self._map_fds = {}; self._prog_fds = {}
        FIELD_STORE.register("bpf_object", self)
    @classmethod
    def open(cls, spec):
        return cls(spec)
    def load(self):
        fd = 100
        for mspec in self._spec.get("maps", []):
            m = BpfMap(mspec, fd); fd += 1
            self.maps[m.name] = m; self._map_fds[m.name] = m.fd
        for pspec in self._spec.get("programs", []):
            p = BpfProgram(pspec, fd); fd += 1
            self.programs[p.name] = p; self._prog_fds[p.name] = p.fd
        self.loaded = True; return 0
    def map_fd(self, name): return self._map_fds[name]
    def prog_fd(self, name): return self._prog_fds[name]
    def find_map(self, name): return self.maps.get(name)
    def find_program(self, name): return self.programs.get(name)

def bpf_object__open(spec): return BpfObject.open(spec)
def bpf_object__load(obj): return obj.load()
