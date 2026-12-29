import cowfield as C
def test_create_and_map():
 s=C.Store(); s.create("seg",3); assert s.exists("seg") and s.segment_pages("seg")==3
def test_shared_write_visible():
 s=C.Store(); s.create("seg",2); m1=s.map("seg"); m2=s.map("seg"); m1.write_page(0,b"hello"); assert m2.read_page(0)[:5]==b"hello"
def test_private_reads_shared():
 s=C.Store(); s.create("seg",2); sh=s.map("seg"); sh.write_page(1,b"data"); p=s.map("seg",private=True); assert p.read_page(1)[:4]==b"data" and p.page_is_shared(1)
def test_cow_write_diverges():
 s=C.Store(); s.create("seg",2); sh=s.map("seg"); sh.write_page(0,b"orig"); p=s.map("seg",private=True); p.write_page(0,b"mine"); assert p.read_page(0)[:4]==b"mine" and sh.read_page(0)[:4]==b"orig"
def test_cow_other_private_unaffected():
 s=C.Store(); s.create("seg",1); p1=s.map("seg",private=True); p2=s.map("seg",private=True); p1.write_page(0,b"one"); assert p2.read_page(0)==bytes(16) and p2.page_is_shared(0)
def test_private_counts():
 s=C.Store(); s.create("seg",3); p=s.map("seg",private=True); p.write_page(0,b"x"); p.write_page(2,b"y"); assert p.private_page_count()==2 and p.shared_page_count()==1
def test_refcount_after_cow():
 s=C.Store(); s.create("seg",1); assert s.page_refcount("seg",0)==1; p=s.map("seg",private=True); p.write_page(0,b"x"); assert s.page_refcount("seg",0)==2
def test_shared_write_after_cow_not_seen_by_private():
 s=C.Store(); s.create("seg",1); p=s.map("seg",private=True); p.write_page(0,b"mine"); sh=s.map("seg"); sh.write_page(0,b"new!"); assert p.read_page(0)[:4]==b"mine"
def test_page_padding():
 s=C.Store(); s.create("seg",1); m=s.map("seg"); m.write_page(0,b"ab"); assert m.read_page(0)==b"ab"+bytes(14)
def test_unlink():
 s=C.Store(); s.create("seg",1); s.unlink("seg"); assert not s.exists("seg")
def test_second_write_same_private_page_no_extra_ref():
 s=C.Store(); s.create("seg",1); p=s.map("seg",private=True); p.write_page(0,b"a"); p.write_page(0,b"b"); assert s.page_refcount("seg",0)==2 and p.read_page(0)[:1]==b"b"
def test_close_drops_private():
 s=C.Store(); s.create("seg",1); p=s.map("seg",private=True); p.write_page(0,b"x"); p.close(); assert p.private_page_count()==0
