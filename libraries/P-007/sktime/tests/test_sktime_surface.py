import sktimefield as F
Y=[1.0,2.0,3.0,4.0,5.0]
def test_naive_last(): assert F.NaiveForecaster("last").fit(Y).predict([1,2])==[5.0,5.0]
def test_naive_mean(): assert F.NaiveForecaster("mean").fit(Y).predict([1])==[3.0]
def test_naive_drift(): assert F.NaiveForecaster("drift").fit([0.0,10.0]).predict([1,2])==[20.0,30.0]
def test_naive_seasonal():
    assert F.NaiveForecaster("last",sp=2).fit([1.0,2.0,3.0,4.0]).predict([1,2,3])==[3.0,4.0,3.0]
def test_moving_average():
    assert F.MovingAverageForecaster(window=2).fit([2.0,4.0]).predict([1])==[3.0]
def test_trend():
    out=F.TrendForecaster().fit([1.0,3.0,5.0]).predict([1]); assert abs(out[0]-7.0)<1e-9
def test_split():
    tr,te=F.train_test_split_ts(Y,2); assert tr==[1.0,2.0,3.0] and te==[4.0,5.0]
def test_mae_metric(): assert F.mean_absolute_error([1,2],[1,4])==1.0
def test_mse(): assert F.mean_squared_error([0],[3])==9.0
def test_rmse_metric(): assert F.root_mean_squared_error([0],[3])==3.0
def test_boxcox_log():
    t=F.BoxCoxTransformer(0.0); out=t.fit_transform([1.0]); assert out==[0.0]
def test_boxcox_roundtrip():
    t=F.BoxCoxTransformer(2.0); z=t.fit_transform([3.0]); assert abs(t.inverse_transform(z)[0]-3.0)<1e-9
def test_fit_predict(): assert F.NaiveForecaster("last").fit_predict(Y,[1])==[5.0]
def test_digest(): assert len(F.series_digest(Y))==64
def test_stamps():
    F.NaiveForecaster("last").fit(Y).predict([1]); assert F.last_run_ordered() is True
