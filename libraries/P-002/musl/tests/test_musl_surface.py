import muslfield as m
def test_stdio_roundtrip():
    f=m.fopen("/tmp-note","w"); assert m.fwrite(f,b"hello\nworld")==11; m.fclose(f)
    f=m.fopen("/tmp-note","r"); assert m.fgets(f)=="hello\n"; assert m.fread(f,5)==b"world"; m.fclose(f)
def test_stdio_seek_and_fputs():
    f=m.fopen("/seek","w"); m.fputs(f,"abcdef"); m.fseek(f,2); assert m.ftell(f)==2; assert m.fread(f,2)==b"cd"; m.fclose(f)
def test_string_functions():
    assert m.strlen("phi")==3; assert m.strcpy("musl")=="musl"; assert m.strncpy("phi",5)=="phi\x00\x00"
    assert m.strcmp("b","a")==1; assert m.strncmp("phix","phiy",3)==0; assert m.strcat("ph","i")=="phi"; assert m.strncat("ph","ixx",1)=="phi"
    assert m.strchr("hello","l")=="llo"; assert m.strrchr("hello","l")=="lo"; assert m.strstr("hello","ell")=="ello"; assert m.strchr("hi","z") is None
def test_memory_functions():
    assert m.memcpy(None,b"abcd",2)==b"ab"; assert m.memmove(None,b"abcd",3)==b"abc"; assert m.memset(65,3)==b"AAA"
    assert m.memcmp(b"a",b"b")==-1; assert m.memchr(b"abc",98)==b"bc"; assert m.memchr(b"abc",122) is None
def test_malloc_free_realloc():
    b=m.malloc(4); b.write(b"wxyz"); assert b.read()==b"wxyz"; b2=m.realloc(b,6); assert b2.read(4)==b"wxyz"; assert b.freed is True; m.free(b2); assert b2.freed is True
    c=m.calloc(2,3); assert c.read()==bytes(6)
def test_math_core():
    assert m.f_sqrt(16.0)==4.0; assert m.f_pow(2.0,10.0)==1024.0; assert m.f_fabs(-2.5)==2.5
    assert m.f_floor(2.7)==2; assert m.f_ceil(2.1)==3; assert abs(m.f_exp(0.0)-1.0)<1e-12; assert abs(m.f_log(m.f_exp(1.0))-1.0)<1e-9
    assert abs(m.f_sin(0.0))<1e-12; assert abs(m.f_cos(0.0)-1.0)<1e-12; assert abs(m.f_tan(0.0))<1e-12; assert abs(m.f_log10(100.0)-2.0)<1e-12; assert m.f_fmod(5.5,2.0)==1.5
def test_time_surface():
    t=m.make_time(2024,1,2,3,4,5); bt=m.break_time(t)
    assert (bt.tm_year,bt.tm_mon,bt.tm_mday,bt.tm_hour,bt.tm_min,bt.tm_sec)==(2024,1,2,3,4,5)
    assert m.format_time("%Y-%m-%d", t)=="2024-01-02"
def test_timestamp_classification():
    assert m.classify_file_timestamp()=="guest data (stands unchanged)"
def test_rand_deterministic():
    m.srand(42); a=[m.rand() for _ in range(3)]; m.srand(42); b=[m.rand() for _ in range(3)]; assert a==b and all(x>=0 for x in a)
