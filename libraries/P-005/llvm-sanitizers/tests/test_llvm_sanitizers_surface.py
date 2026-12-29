import sanitizersfield as S
def test_shadow_starts_addressable():
    s = S.Sanitizer(64); assert s.shadow_byte(0) == 0 and s.is_addressable(63) is True
def test_poison_blocks_access():
    s = S.Sanitizer(64); s.poison_region(16, 8)
    assert s.shadow_byte(16) == S.POISONED and s.is_addressable(16) is False
def test_check_access_reports_asan():
    s = S.Sanitizer(64); s.poison_region(16, 8)
    assert s.check_access(0, 8) is True; assert s.check_access(16, 8) is False
    assert s.reports()[-1]["sanitizer"] == "asan" and s.reports()[-1]["error"] == "heap-buffer-overflow"
def test_unpoison_partial():
    s = S.Sanitizer(64); s.poison_region(0, 16); s.unpoison_region(0, 11)
    assert s.is_addressable(10) is True and s.is_addressable(11) is False and s.shadow_byte(8) == 3
def test_msan_uninitialized():
    s = S.Sanitizer(64); assert s.check_initialized(0, 8) is False
    assert s.reports()[-1]["sanitizer"] == "msan"
def test_msan_initialized():
    s = S.Sanitizer(64); s.set_initialized(0, 8); assert s.check_initialized(0, 8) is True
def test_tsan_race():
    s = S.Sanitizer(64)
    assert s.record_access(1, 0, True) is False; assert s.record_access(2, 0, False) is True
    assert s.reports()[-1]["error"] == "data-race"
def test_tsan_no_race_same_thread():
    s = S.Sanitizer(64); s.record_access(1, 0, True); assert s.record_access(1, 0, True) is False
def test_tsan_no_race_read_read():
    s = S.Sanitizer(64); s.record_access(1, 0, False); assert s.record_access(2, 0, False) is False
def test_ubsan_divide():
    s = S.Sanitizer(64); assert s.check_divide(10, 2) == 5; assert s.check_divide(1, 0) is None
    assert s.reports()[-1]["sanitizer"] == "ubsan"
def test_ubsan_shift():
    s = S.Sanitizer(64); assert s.check_shift(1, 4) == 16; assert s.check_shift(1, 64) is None
def test_lsan_leaks():
    s = S.Sanitizer(64); a = s.register_alloc(0, 32); b = s.register_alloc(64, 16)
    s.set_reachable(b, False)
    assert s.detect_leaks() == [{"id": b, "address": 64, "size": 16}] and s.leak_bytes() == 16 and a != b
def test_suppressions_and_clear():
    s = S.Sanitizer(64); s.add_suppression("race:foo"); assert s.is_suppressed("race:foo") is True
    s.check_divide(1, 0); assert s.report_count() == 1; s.clear_reports(); assert s.report_count() == 0
