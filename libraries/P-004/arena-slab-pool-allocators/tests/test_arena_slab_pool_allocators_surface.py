import arenafield as A
def test_arena_alloc_offsets():
 a=A.Arena(64); assert a.alloc("x",8)==0 and a.alloc("y",16)==8 and a.offset_of("y")==8 and a.size_of("x")==8
def test_arena_used_remaining():
 a=A.Arena(64); a.alloc("x",8); assert a.used()==8 and a.remaining()==56 and a.capacity()==64 and a.block_count()==1
def test_arena_reset():
 a=A.Arena(32); a.alloc("x",8); a.reset(); assert a.used()==0 and a.block_count()==0 and a.alloc("z",4)==0
def test_arena_exhausted():
 a=A.Arena(8)
 try: a.alloc("big",16); assert False
 except MemoryError: pass
def test_slab_alloc_free():
 s=A.Slab(16,3); assert s.alloc("a")==0 and s.alloc("b")==16 and s.free_count()==1 and s.live_count()==2
def test_slab_reuse_after_free():
 s=A.Slab(16,2); s.alloc("a"); s.alloc("b"); s.free("a"); assert s.alloc("c")==0
def test_slab_exhausted():
 s=A.Slab(8,1); s.alloc("a")
 try: s.alloc("b"); assert False
 except MemoryError: pass
def test_pool_acquire_release():
 p=A.Pool(32,2); assert p.acquire("o1")==0 and p.in_use()==1 and p.available()==1; p.release("o1"); assert p.available()==2
def test_pool_reuse():
 p=A.Pool(32,2); p.acquire("a"); p.acquire("b"); p.release("a"); assert p.acquire("c")==0
def test_pool_object_size(): assert A.Pool(24,4).object_size()==24 and A.Slab(24,4).slot_size()==24
def test_pool_exhausted():
 p=A.Pool(8,1); p.acquire("a")
 try: p.acquire("b"); assert False
 except MemoryError: pass
