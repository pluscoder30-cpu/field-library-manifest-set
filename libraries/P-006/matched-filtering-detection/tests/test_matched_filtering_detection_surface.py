import math, matchedfield as M
TPL=[1.0,2.0,1.0]
def test_correlate_exact_values():
 assert M.correlate_template([1.0,2.0,1.0,0.0],TPL)==[6.0,4.0]
def test_correlate_matches_definition():
 rec=[0.5,-1.0,2.0,1.5,0.25,3.0]; tpl=[2.0,-0.5,1.0]
 expect=[sum(rec[k+j]*tpl[j] for j in range(3)) for k in range(len(rec)-2)]
 got=M.correlate_template(rec,tpl)
 assert len(got)==len(expect) and all(abs(a-b)<1e-12 for a,b in zip(got,expect))
def test_matched_filter_output_is_correlation():
 rec=[0.0,1.0,2.0,1.0,0.0]
 assert M.matched_filter_output(rec,TPL)==M.correlate_template(rec,TPL)
def test_peak_at_embedded_template():
 rec=[0.0,0.0]+TPL+[0.0,0.0]; peak=M.correlation_peak(M.correlate_template(rec,TPL))
 assert peak["lag"]==2 and abs(peak["value"]-6.0)<1e-12 and abs(peak["magnitude"]-6.0)<1e-12
def test_peak_negative_template():
 peak=M.correlation_peak([1.0,-5.0,2.0])
 assert peak["lag"]==1 and peak["value"]==-5.0 and peak["magnitude"]==5.0
def test_energies():
 assert M.signal_energy([3.0,4.0])==25.0 and M.template_energy(TPL)==6.0
def test_output_snr_perfect_match():
 rec=[0.0]+TPL+[0.0]; s=M.output_snr(rec,TPL)
 assert abs(s-6.0)<1e-12
def test_output_snr_db():
 rec=[0.0]+TPL+[0.0]; db=M.output_snr_db(rec,TPL)
 assert abs(db-10.0*math.log10(6.0))<1e-9
def test_detect_above_threshold():
 rec=[0.1,0.0]+TPL+[0.0,0.2]
 assert M.detect_signal(rec,TPL,5.0) is True
def test_detect_below_threshold():
 rec=[0.1,0.0,0.2,0.0,0.1]
 assert M.detect_signal(rec,TPL,5.0) is False
def test_detect_absent_signal_is_false():
 assert M.MatchedFilterDetector(TPL,1.0).detect() is False
def test_detection_report_fields():
 rec=[0.0,0.0]+TPL+[0.0]; r=M.detection_report(rec,TPL,5.0)
 assert r["detected"] is True and r["peak_lag"]==2 and abs(r["peak_value"]-6.0)<1e-12
 assert abs(r["snr"]-6.0)<1e-12 and r["threshold"]==5.0 and r["template_energy"]==6.0
def test_detector_process_and_peak():
 d=M.MatchedFilterDetector(TPL,5.0); corr=d.process([0.0]+TPL+[0.0])
 assert corr==M.correlate_template([0.0]+TPL+[0.0],TPL) and d.peak()["lag"]==1
def test_threshold_property_roundtrip():
 d=M.MatchedFilterDetector(TPL,5.0); assert d.threshold==5.0
 d.threshold=2.5; assert d.threshold==2.5
 assert M.detect_signal([0.0]+TPL+[0.0],TPL,2.5) is True
def test_template_property_and_setter():
 d=M.MatchedFilterDetector(TPL,5.0); assert d.template==TPL
 d.template=[1.0,1.0]; assert d.template==[1.0,1.0]
 assert d.process([0.0,1.0,1.0,0.0])==[1.0,2.0,1.0]
def test_scaled_template_scales_peak():
 rec=[0.0,2.0,4.0,2.0,0.0]; peak=M.correlation_peak(M.correlate_template(rec,TPL))
 assert abs(peak["value"]-12.0)<1e-12 and peak["lag"]==1
def test_empty_and_long_template_rejected():
 for fn in (lambda: M.correlate_template([],TPL), lambda: M.correlate_template([1.0],[1.0,2.0]), lambda: M.correlation_peak([])):
  try: fn(); assert False
  except ValueError: pass
def test_zero_template_energy_rejected():
 try: M.output_snr([1.0,2.0,3.0],[0.0,0.0]); assert False
 except ValueError: pass
