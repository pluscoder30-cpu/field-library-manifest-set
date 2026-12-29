import memkindfield as M
def test_default_kinds():
    m = M.Memkind(); assert m.get_kinds() == ["DEFAULT", "HIGHEST_CAPACITY", "INTERLEAVE", "LOCAL"]
    assert m.kind_exists("DEFAULT") is True and m.kind_exists("NOPE") is False
def test_create_kind():
    m = M.Memkind(); assert m.create_kind("FAST", 4096) is True; assert m.create_kind("FAST", 4096) is False
    assert m.kind_exists("FAST") is True
def test_malloc_offsets():
    m = M.Memkind(); assert m.malloc("DEFAULT", 100) == ("DEFAULT", 0); assert m.malloc("DEFAULT", 100) == ("DEFAULT", 112)
def test_malloc_unknown_kind():
    m = M.Memkind(); assert m.malloc("NOPE", 16) is None
def test_malloc_exceeds_kind():
    m = M.Memkind(); m.create_kind("SMALL", 256); assert m.malloc("SMALL", 1024) is None
def test_free_and_reuse():
    m = M.Memkind(); a = m.malloc("LOCAL", 64); assert m.free("LOCAL", a[1]) is True
    assert m.malloc("LOCAL", 64) == a; assert m.free("LOCAL", 9999) is False
def test_usable_size():
    m = M.Memkind(); a = m.malloc("DEFAULT", 100); assert m.usable_size("DEFAULT", a[1]) == 112
    assert m.usable_size("DEFAULT", 555) == 0
def test_realloc_grow():
    m = M.Memkind(); a = m.malloc("DEFAULT", 32); b = m.realloc("DEFAULT", a[1], 500)
    assert b is not None and m.usable_size("DEFAULT", b[1]) >= 500
def test_realloc_shrink_same():
    m = M.Memkind(); a = m.malloc("DEFAULT", 128); assert m.realloc("DEFAULT", a[1], 16) == a
def test_default_kind_policy():
    m = M.Memkind(); assert m.get_default_kind() == "DEFAULT"
    assert m.set_default_kind("LOCAL") is True; assert m.malloc_default(16) == ("LOCAL", 0)
    assert m.set_default_kind("NOPE") is False
def test_kind_stats():
    m = M.Memkind(); m.malloc("INTERLEAVE", 160)
    s = m.kind_stats("INTERLEAVE"); assert s["allocated"] == 160 and s["free"] == 1048576 - 160
def test_coalesce_on_free():
    m = M.Memkind(); a = m.malloc("DEFAULT", 64); b = m.malloc("DEFAULT", 64)
    m.free("DEFAULT", a[1]); m.free("DEFAULT", b[1])
    s = m.kind_stats("DEFAULT"); assert s["largest_free"] == 1048576 and s["blocks"] == 1
def test_kinds_isolated():
    m = M.Memkind(); m.malloc("DEFAULT", 64)
    assert m.kind_stats("LOCAL")["allocated"] == 0 and set(m.total_stats().keys()) == set(m.get_kinds())
