import pmdkfield as P
def test_libraries(): assert P.LIBRARIES==["libpmem","libpmem2","libpmemobj","libpmemblk","libpmemlog","libpmempool"]
def test_alloc_read():
 p=P.PersistentPool("pool1"); h=p.allocate(b"hello"); assert p.read(h)==b"hello"
def test_write():
 p=P.PersistentPool("x"); h=p.allocate(b"a"); p.write(h,b"b"); assert p.read(h)==b"b"
def test_write_missing():
 p=P.PersistentPool("x")
 try: p.write(999,b"b"); assert False
 except KeyError: pass
def test_delete():
 p=P.PersistentPool("x"); h=p.allocate(b"a"); assert p.delete(h) and not p.delete(h) and p.read(h) is None
def test_flush_persisted():
 p=P.PersistentPool("x"); h=p.allocate(b"data"); assert not p.is_persisted(h); p.flush(h); assert p.is_persisted(h)
def test_persist_all():
 p=P.PersistentPool("x"); p.allocate(b"a"); p.allocate(b"b"); assert p.persist()==2 and p.stats()["persisted"]==2
def test_recover():
 p=P.PersistentPool("x"); h=p.allocate(b"keep"); p.flush(h); assert p.recover()=={h:b"keep"}
def test_capacity():
 p=P.PersistentPool("x",capacity=1); p.allocate(b"a")
 try: p.allocate(b"b"); assert False
 except MemoryError: pass
def test_stats():
 p=P.PersistentPool("mypool",capacity=10); p.allocate(b"ab"); s=p.stats(); assert s["live"]==1 and s["name"]=="mypool"
def test_unflushed_not_recovered():
 p=P.PersistentPool("x"); p.allocate(b"a"); assert p.recover()=={}
def test_write_after_flush_unpersisted():
 p=P.PersistentPool("x"); h=p.allocate(b"a"); p.flush(h); p.write(h,b"z"); assert not p.is_persisted(h)
