import swapstorefield as S
def test_store_fetch_roundtrip():
 s=S.SwapStore(4); s.store(1,b"hello world"*10); assert s.fetch(1)==b"hello world"*10
def test_miss_default():
 s=S.SwapStore(2); assert s.fetch(9) is None and s.fetch(9,b"x")==b"x" and s.stats()["misses"]==2
def test_compression_shrinks():
 s=S.SwapStore(4); n=s.store(1,b"A"*1000); assert n<200 and s.stats()["original_bytes"]==1000
def test_lru_eviction():
 s=S.SwapStore(2); s.store(1,b"a"); s.store(2,b"b"); s.fetch(1); s.store(3,b"c"); assert s.contains(2) is False and s.pages_lru()==[1,3]
def test_eviction_count():
 s=S.SwapStore(1); s.store(1,b"a"); s.store(2,b"b"); assert s.stats()["evictions"]==1 and s.size()==1
def test_overwrite():
 s=S.SwapStore(3); s.store(1,b"old"); s.store(1,b"new data"); assert s.fetch(1)==b"new data" and s.size()==1
def test_remove_clear():
 s=S.SwapStore(3); s.store(1,b"a"); assert s.remove(1) is True and s.remove(1) is False; s.store(2,b"b"); s.clear(); assert s.size()==0
def test_swap_aliases():
 s=S.SwapStore(2); s.swap_out(7,b"page"); assert s.swap_in(7)==b"page"
def test_empty_page():
 s=S.SwapStore(2); s.store(1,b""); assert s.fetch(1)==b""
def test_stats_hits():
 s=S.SwapStore(3); s.store(1,b"a"); s.fetch(1); s.fetch(2); st=s.stats(); assert st["hits"]==1 and st["misses"]==1 and st["stored"]==1
def test_binary_page():
 s=S.SwapStore(2); d=bytes(range(256)); s.store(5,d); assert s.fetch(5)==d
def test_capacity_guard():
 try:
  S.SwapStore(0); assert False
 except ValueError: pass
