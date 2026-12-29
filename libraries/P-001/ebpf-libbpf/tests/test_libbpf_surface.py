
import pytest
import bpffield as bpf

SPEC = {"name": "demo", "maps": [
    {"name": "counts", "type": 1, "key_size": 4, "value_size": 8, "max_entries": 4},
    {"name": "slots", "type": 2, "key_size": 4, "value_size": 4, "max_entries": 2}],
    "programs": [{"name": "on_packet", "sec": "xdp"}]}
K1 = (1).to_bytes(4, "little"); K2 = (2).to_bytes(4, "little"); K3 = (3).to_bytes(4, "little")
V1 = (100).to_bytes(8, "little"); V2 = (200).to_bytes(8, "little")

def loaded():
    obj = bpf.BpfObject.open(SPEC); assert obj.load() == 0; return obj

def test_open_load_and_fds():
    obj = loaded()
    assert obj.loaded and obj.map_fd("counts") == 100 and obj.map_fd("slots") == 101
    assert obj.prog_fd("on_packet") == 102
    assert obj.find_map("nope") is None and obj.find_program("on_packet").sec == "xdp"

def test_map_update_lookup():
    m = loaded().maps["counts"]
    assert m.lookup(K1) is None
    assert m.update(K1, V1) == 0
    assert m.lookup(K1) == V1 and m.count() == 1

def test_map_update_flags():
    m = loaded().maps["counts"]; m.update(K1, V1)
    with pytest.raises(FileExistsError): m.update(K1, V2, bpf.BPF_NOEXIST)
    with pytest.raises(KeyError): m.update(K2, V2, bpf.BPF_EXIST)
    m.update(K1, V2, bpf.BPF_EXIST); assert m.lookup(K1) == V2

def test_map_delete():
    m = loaded().maps["counts"]; m.update(K1, V1)
    assert m.delete(K1) == 0 and m.lookup(K1) is None
    with pytest.raises(KeyError): m.delete(K1)

def test_map_full():
    m = loaded().maps["slots"]
    m.update(K1, b"aaaa"); m.update(K2, b"bbbb")
    with pytest.raises(OverflowError): m.update(K3, b"cccc")

def test_size_checks():
    m = loaded().maps["counts"]
    with pytest.raises(ValueError): m.update(b"xx", V1)
    with pytest.raises(ValueError): m.lookup(b"xx")

def test_get_next_key_iteration():
    m = loaded().maps["counts"]
    for k, v in [(K2, V2), (K1, V1), (K3, V1)]: m.update(k, v)
    seen = []; key = m.get_next_key(None)
    while key is not None:
        seen.append(key); key = m.get_next_key(key)
    assert seen == [K1, K2, K3]

def test_attach_surface_and_link():
    obj = loaded(); prog = obj.programs["on_packet"]
    link = prog.attach("eth0")
    assert link.target == "eth0" and prog.attached is link
    assert link.destroy() == 0 and link.destroyed
