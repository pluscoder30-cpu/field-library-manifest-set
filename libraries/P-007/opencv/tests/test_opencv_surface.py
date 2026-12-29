import cvfield as F
IMG=[[0.0,10.0],[20.0,30.0]]
def test_add(): assert F.add(IMG,IMG)==[[0.0,20.0],[40.0,60.0]]
def test_subtract(): assert F.subtract(IMG,IMG)==[[0.0,0.0],[0.0,0.0]]
def test_multiply(): assert F.multiply_scalar(IMG,2)==[[0.0,20.0],[40.0,60.0]]
def test_mean(): assert F.mean(IMG)==15.0
def test_sum(): assert F.sum_elems(IMG)==60.0
def test_threshold(): assert F.threshold(IMG,15)==[[0.0,0.0],[255.0,255.0]]
def test_gray():
    out=F.cvt_gray([[(255.0,0.0,0.0)]]); assert abs(out[0][0]-76.245)<1e-6
def test_blur_center():
    img=[[0.0]*3,[0.0,9.0,0.0],[0.0]*3]; assert abs(F.blur(img)[1][1]-1.0)<1e-9
def test_sobel_shape():
    out=F.sobel_x([[0.0]*3,[0.0]*3,[10.0]*3]); assert out[1][1]==40.0
def test_resize(): assert F.resize_nearest(IMG,4,4)[3][3]==30.0
def test_flip(): assert F.flip(IMG,0)==[[20.0,30.0],[0.0,10.0]]
def test_transpose(): assert F.transpose(IMG)==[[0.0,20.0],[10.0,30.0]]
def test_normalize():
    out=F.normalize_minmax(IMG); assert out[0][0]==0.0 and out[1][1]==255.0
def test_count(): assert F.count_nonzero(IMG)==3
def test_digest(): assert len(F.image_digest(IMG))==64
def test_stamps():
    F.image_digest(IMG); assert F.last_run_ordered() is True
