import mmapfield as P
def fresh(name, size=64, stamp=None):
    P.delete(name); return P.create(name, size, guest_stamp=stamp)
def test_create_and_exists():
    fresh("t-create"); assert P.exists("t-create") is True; assert P.exists("t-absent") is False
def test_create_duplicate_raises():
    fresh("t-dup")
    try:
        P.create("t-dup", 8); assert False
    except ValueError: pass
def test_write_read_roundtrip():
    m = fresh("t-rw"); assert m.write(0, b"phi-field") == 9; assert m.read(0, 9) == b"phi-field"
def test_write_out_of_bounds():
    m = fresh("t-oob", 8)
    try:
        m.write(6, b"abc"); assert False
    except ValueError: pass
def test_read_out_of_bounds():
    m = fresh("t-roob", 8)
    try:
        m.read(4, 8); assert False
    except ValueError: pass
def test_persistence_across_reopen():
    m = fresh("t-persist"); m.write(4, b"stay"); m.sync(); m.close()
    r = P.open_existing("t-persist"); assert r.read(4, 4) == b"stay" and r.stats()["syncs"] == 1
def test_open_missing_raises():
    P.delete("t-missing")
    try:
        P.open_existing("t-missing"); assert False
    except KeyError: pass
def test_sync_counts():
    m = fresh("t-sync"); assert m.sync() is True; m.sync(); assert m.stats()["syncs"] == 2
def test_resize_grow_and_shrink():
    m = fresh("t-resize", 16); m.write(0, b"abcd")
    assert m.resize(32) == 32 and m.read(0, 4) == b"abcd" and m.resize(8) == 8 and m.size == 8
def test_delete():
    fresh("t-del"); assert P.delete("t-del") is True; assert P.delete("t-del") is False; assert P.exists("t-del") is False
def test_names_sorted():
    fresh("t-b"); fresh("t-a"); ns = P.names(); assert ns == sorted(ns) and "t-a" in ns and "t-b" in ns
def test_guest_stamp_carried():
    m = fresh("t-stamp", 16, stamp="guest-2026-12-15")
    assert m.stats()["guest_stamp"] == "guest-2026-12-15" and m.stats()["writes"] == 0
    m.write(0, b"xy"); assert m.stats()["writes"] == 1
def test_closed_mapping_raises():
    m = fresh("t-closed"); m.close()
    try:
        m.read(0, 1); assert False
    except ValueError: pass
