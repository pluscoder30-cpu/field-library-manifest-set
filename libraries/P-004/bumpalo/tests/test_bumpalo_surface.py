import bumpalofield as B
def test_alloc_offsets():
 b=B.Bump(64); assert b.alloc("a")==0 and b.alloc("b")==8 and b.get(0)=="a"
def test_allocated_bytes_count():
 b=B.Bump(64); b.alloc("a",8); b.alloc("c",16); assert b.allocated_bytes()==24 and b.allocations()==2
def test_chunk_growth():
 b=B.Bump(16); b.alloc("a",8); b.alloc("b",8); assert b.chunk_count()==1; b.alloc("c",8); assert b.chunk_count()==2 and b.capacity()==32
def test_alloc_slice():
 b=B.Bump(64); offs=b.alloc_slice([10,20,30]); assert offs==[0,8,16] and b.get(16)==30
def test_alloc_str():
 b=B.Bump(64); o=b.alloc_str("hello",8); assert b.get(o)=="hello"
def test_reset():
 b=B.Bump(64); b.alloc("a"); b.reset(); assert b.allocated_bytes()==0 and b.allocations()==0 and b.chunk_count()==1 and b.alloc("z")==0
def test_oversize():
 b=B.Bump(16)
 try: b.alloc("big",32); assert False
 except MemoryError: pass
def test_chunk_capacity(): assert B.Bump(128).chunk_capacity()==128
def test_values_kept_across_chunks():
 b=B.Bump(16); a=b.alloc("first",16); c=b.alloc("second",8); assert b.get(a)=="first" and b.get(c)=="second"
def test_default_chunk():
 b=B.Bump(); assert b.chunk_capacity()==256 and b.capacity()==256
