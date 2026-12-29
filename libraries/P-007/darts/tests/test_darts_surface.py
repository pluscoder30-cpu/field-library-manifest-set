import dartsfield as F
TS=F.TimeSeries.from_values([1,2,3,4,5])
def test_values(): assert TS.values()==[1.0,2.0,3.0,4.0,5.0]
def test_mean(): assert TS.mean()==3.0
def test_std(): assert abs(TS.std()-1.4142135623730951)<1e-12
def test_sum_min_max(): assert TS.sum()==15.0 and TS.min()==1.0 and TS.max()==5.0
def test_slice(): assert TS.slice(1,3).values()==[2.0,3.0]
def test_split():
    a,b=TS.split_before(3); assert a.values()==[1.0,2.0,3.0] and b.values()==[4.0,5.0]
def test_diff(): assert TS.diff().values()==[1.0,1.0,1.0,1.0]
def test_mae(): assert F.mae([1,2,3],[1,2,4])==1/3
def test_rmse(): assert abs(F.rmse([0],[3])-3.0)<1e-12
def test_naive_seasonal():
    m=F.NaiveSeasonal(K=2).fit(F.TimeSeries.from_values([1,2,3,4])); assert m.predict(3).values()==[3.0,4.0,3.0]
def test_naive_drift():
    m=F.NaiveDrift().fit(F.TimeSeries.from_values([0,10])); assert m.predict(2).values()==[20.0,30.0]
def test_moving_average():
    m=F.MovingAverageModel(window=2).fit(F.TimeSeries.from_values([2,4])); assert m.predict(1).values()==[3.0]
def test_exp_smoothing():
    m=F.ExponentialSmoothing(alpha=1.0).fit(F.TimeSeries.from_values([1,5])); assert m.predict(2).values()==[5.0,5.0]
def test_digest(): assert len(F.series_digest(TS))==64
def test_stamps():
    m=F.NaiveSeasonal(K=1).fit(TS); m.predict(1); assert F.last_run_ordered() is True
