import openaccfield as A
def acc(): return A.Acc()
def test_copyin_present_copyout():
 a=acc(); a.copyin("x",[1.,2.,3.]); assert a.is_present("x") and a.copyout("x")==[1.,2.,3.]
def test_create_delete():
 a=acc(); assert a.create("y",3)==[0.,0.,0.]; a.delete("y"); assert not a.is_present("y")
def test_parallel_loop():
 a=acc(); out=[0.0]*5; a.parallel_loop(5,lambda i: out.__setitem__(i,float(i*2))); assert out==[0.,2.,4.,6.,8.]
def test_kernels_loop():
 a=acc(); seen=[]; a.kernels_loop(3,lambda i: seen.append(i)); assert seen==[0,1,2]
def test_data_region_roundtrip():
 a=acc(); a.enter_data({"copyin":{"v":[4.,5.]},"create":{"w":2}}); assert a.is_present("v") and a.is_present("w")
 out=a.exit_data({"copyout":["v"],"delete":["w"]}); assert out["v"]==[4.,5.] and not a.is_present("w")
def test_update_device_self():
 a=acc(); a.copyin("z",[1.]); a.update_device("z",[9.]); assert a.device_data("z")==[9.] and a.update_self("z")==[9.] and a.host_data("z")==[9.]
def test_reduction():
 a=acc(); assert a.reduction([1.,2.,3.])==6.0 and a.reduction([1.,2.,3.],"max")==3.0 and a.reduction([1.,2.,3.],"min")==1.0
def test_parallel_alias():
 a=acc(); seen=[]; a.parallel(2,lambda i: seen.append(i)); assert seen==[0,1]
def test_device_num():
 a=acc(); a.set_device_num(1); assert a.get_device_num()==1
def test_absent_not_present(): assert not acc().is_present("nope")
