import math
import ukffield as U
def fx(p): return [p[0]+p[1], p[1]]
def hx(p): return [p[0]]
def test_weights_sum():
    wm,wc,lam=U.weights(2); assert abs(sum(wm)-1.0)<1e-9 and abs(lam-0.0)<1e-12
def test_sigma_point_count_and_mean():
    pts,wm,wc=U.sigma_points([1.0,2.0],[[1.0,0.0],[0.0,4.0]])
    assert len(pts)==5
    m,c=U.unscented_transform(pts,wm,wc); assert abs(m[0]-1.0)<1e-9 and abs(m[1]-2.0)<1e-9
def test_unscented_transform_recovers_cov():
    pts,wm,wc=U.sigma_points([0.0,0.0],[[1.0,0.5],[0.5,2.0]])
    m,c=U.unscented_transform(pts,wm,wc); assert abs(c[0][0]-1.0)<1e-8 and abs(c[0][1]-0.5)<1e-8 and abs(c[1][1]-2.0)<1e-8
def test_predict_linear():
    m,c=U.predict([0.0,1.0],[[1.0,0.0],[0.0,1.0]],fx,[[0.01,0.0],[0.0,0.01]])
    assert abs(m[0]-1.0)<1e-9 and abs(m[1]-1.0)<1e-9
def test_update_pulls_to_measurement():
    m,c=U.update([0.0,1.0],[[1.0,0.0],[0.0,1.0]],[5.0],hx,[[0.1]])
    assert m[0]>2.0 and c[0][0]<1.0
def test_filter_step_runs():
    m,c=U.filter_step([0.0,1.0],[[1.0,0.0],[0.0,1.0]],fx,hx,[1.2],[[0.01,0.0],[0.0,0.01]],[[0.1]])
    assert len(m)==2 and len(c)==2
def test_identity_covariance_sigma_symmetric():
    pts,wm,wc=U.sigma_points([3.0],[[4.0]]); assert len(pts)==3 and abs(pts[1][0]-5.0)<1e-9 and abs(pts[2][0]-1.0)<1e-9
def test_call_stamps_ordered():
    U.predict([0.0,1.0],[[1.0,0.0],[0.0,1.0]],fx,[[0.01,0.0],[0.0,0.01]]); assert U.last_call_ordered() is True and len(U.last_call_stamps())==2
