import pytest, netcdffield as N
def make():
    ds=N.create_dataset(); ds.define_dimension("x",4); ds.define_dimension("time",0); ds.define_dimension("y",3)
    ds.create_variable("temp","double",("x","y"),[float(i) for i in range(12)]); return ds
def test_dimension_sizes():
    ds=make(); assert ds.dimension_size("x")==4 and ds.dimension_sizes()=={"x":4,"time":0,"y":3}
def test_dimension_count_and_unlimited():
    ds=make(); assert ds.dimension_count()==3 and ds.is_unlimited("time") is True and ds.is_unlimited("x") is False
def test_variable_shape_and_size():
    ds=make(); assert ds.variable_shape("temp")==[4,3] and ds.variable_size("temp")==12 and ds.variable_count()==1
def test_variable_data_and_set():
    ds=make(); assert ds.variable_data("temp")==[float(i) for i in range(12)]
    ds.set_data("temp",[2.0]*12); assert ds.variable_data("temp")==[2.0]*12
def test_shape_mismatch_raises():
    ds=N.create_dataset(); ds.define_dimension("x",2)
    with pytest.raises(ValueError): ds.create_variable("v","double",("x",),[1.0])
def test_slice():
    ds=make(); assert ds.slice_variable("temp",3,4)==[3.0,4.0,5.0,6.0]
def test_sum_mean():
    ds=make(); assert ds.variable_sum("temp")==66.0 and ds.variable_mean("temp")==5.5
def test_min_max():
    ds=make(); assert ds.variable_min("temp")==0.0 and ds.variable_max("temp")==11.0
def test_attributes_numeric_and_string():
    ds=make(); ds.set_attribute(None,"scale",2.5); ds.set_attribute(None,"title","sea")
    ds.set_attribute("temp","units","kelvin")
    assert ds.get_attribute(None,"scale")==2.5 and ds.get_attribute(None,"title")=="sea" and ds.get_attribute("temp","units")=="kelvin"
def test_attribute_count():
    ds=make(); ds.set_attribute(None,"a",1.0); ds.set_attribute(None,"b","x"); assert ds.attribute_count()==2 and ds.attribute_count("temp")==0
def test_total_elements():
    ds=make(); ds.create_variable("flag","int",("x",),[1.0,2.0,3.0,4.0]); assert ds.total_elements()==16 and N.total_elements_of(ds)==16
def test_fill_values():
    assert N.fill_value("int")==-2147483647 and abs(N.fill_value("double")-9.969209968386869e36)<1e21
def test_format_name():
    assert make().format_name()=="NETCDF4" and N.create_dataset("NETCDF3_CLASSIC").format_name()=="NETCDF3_CLASSIC"
def test_dimension_update():
    ds=make(); ds.define_dimension("x",5); assert ds.dimension_size("x")==5
def test_call_stamps_ordered():
    N.create_dataset(); assert N.last_call_ordered() is True and len(N.last_call_stamps())==2
