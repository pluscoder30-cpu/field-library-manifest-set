import glibcfield as g
def test_stdio_roundtrip():
    f=g.fopen("/tmp-note","w"); assert g.fwrite(f,b"hello\nworld")==11; g.fclose(f)
    f=g.fopen("/tmp-note","r"); assert g.fgets(f)=="hello\n"; assert g.fread(f,5)==b"world"; g.fclose(f)
def test_stdio_seek():
    f=g.fopen("/seek","w"); g.fwrite(f,"abcdef"); f.seek(2); assert f.tell()==2; assert g.fread(f,2)==b"cd"; g.fclose(f)
def test_string_memory():
    assert g.strlen("phi")==3; assert g.memcpy(None,b"abcd",2)==b"ab"; assert g.memset(65,3)==b"AAA"
    assert g.memcmp(b"a",b"b")==-1; assert g.strcmp("b","a")==1; assert g.strcat("ph","i")=="phi"; assert g.strchr("hello","l")=="llo"; assert g.strchr("hi","z") is None
def test_malloc_free_realloc():
    b=g.malloc(4); b.write(b"wxyz"); assert b.read()==b"wxyz"; b2=g.realloc(b,6); assert b2.read(4)==b"wxyz"; assert b.freed is True; g.free(b2); assert b2.freed is True
    c=g.calloc(2,3); assert c.read()==bytes(6)
def test_libm_core():
    assert g.f_sqrt(16.0)==4.0; assert g.f_pow(2.0,10.0)==1024.0; assert g.f_fabs(-2.5)==2.5
    assert g.f_floor(2.7)==2; assert g.f_ceil(2.1)==3; assert abs(g.f_exp(0.0)-1.0)<1e-12; assert abs(g.f_log(g.f_exp(1.0))-1.0)<1e-9
    assert abs(g.f_sin(0.0))<1e-12; assert abs(g.f_cos(0.0)-1.0)<1e-12
def test_time_surface():
    t=g.make_time(2024,1,2,3,4,5); bt=g.break_time(t)
    assert (bt.tm_year,bt.tm_mon,bt.tm_mday,bt.tm_hour,bt.tm_min,bt.tm_sec)==(2024,1,2,3,4,5)
    assert g.format_time("%Y-%m-%d", t)=="2024-01-02"
def test_locale_surface():
    assert g.setlocale("LC_ALL","C")=="C"; assert g.getlocale()=="C"; assert g.strcoll("a","b")==-1
def test_rand_deterministic():
    g.srand(42); a=[g.rand() for _ in range(3)]; g.srand(42); b=[g.rand() for _ in range(3)]; assert a==b and all(x>=0 for x in a)
