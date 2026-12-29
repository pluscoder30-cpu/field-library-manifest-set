import hipfield as h
def test_errors(): assert h.hipGetErrorString(0)=="hipSuccess"; assert h.hipGetErrorString(1)=="hipErrorInvalidValue"
def test_device(): assert h.hipGetDeviceCount()==1; p=h.hipGetDeviceProperties(); assert p["warpSize"]==64 and p["major"]==9
def test_malloc_memcpy():
    c,b=h.hipMalloc(4); assert c==0
    assert h.hipMemcpy(b, b"abcd")==0
    if hasattr(b,"bytes"): assert b.bytes()==b"abcd"
    else: assert bytes(b)==b"abcd"
def test_malloc_invalid(): assert h.hipMalloc(0)[0]==1
def test_memset():
    c,b=h.hipMalloc(3); h.hipMemset(b,65,3)
    data=b.bytes() if hasattr(b,"bytes") else bytes(b); assert data==b"AAA"
def test_stream(): s=h.hipStreamCreate(); assert h.hipDeviceSynchronize()==0; assert h.hipStreamDestroy(s)==0; assert s["destroyed"] is True
def test_event(): assert h.hipEventElapsedMs(10.0,25.0)==15.0
def test_free(): c,b=h.hipMalloc(2); assert h.hipFree(b)==0
