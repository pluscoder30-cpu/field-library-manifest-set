import typecheckingfield as T
def test_kind_int(): assert T.kind_of(3)=="int"
def test_kind_bool_not_int(): assert T.kind_of(True)=="bool" and not T.check_type(True,"int")
def test_check_number(): assert T.check_type(2.5,"number") and T.check_type(2,"number") and not T.check_type("2","number")
def test_check_str_list_dict(): assert T.check_type("a","str") and T.check_type([1],"list") and T.check_type({},"dict")
def test_validate_ok(): assert T.validate_record({"a":1,"b":"x"},{"a":"int","b":"str"}) is True
def test_validate_bad_and_missing(): assert T.validate_record({"a":"1"},{"a":"int"}) is False and T.validate_record({},{"a":"int"}) is False
def test_count_valid(): assert T.count_valid([1,2,"a",3.0],"int")==2
def test_count_invalid(): assert T.count_invalid([1,2,"a"],"int")==1
def test_all_any(): assert T.all_of_type([1,2],"int") is True and T.any_of_type(["a",1],"int") is True and T.any_of_type(["a"],"int") is False
def test_first_invalid(): assert T.first_invalid_index([1,2,"a",4],"int")==2 and T.first_invalid_index([1,2],"int")==-1
def test_total_length(): assert T.total_length(["ab","c",5,"def"])==6
def test_range_and_mean_sorted():
    assert T.check_range(5,1,10) is True and T.check_range(50,1,10) is False
    assert T.mean_number([2.0,4.0])==3.0 and T.is_sorted_numbers([1,2,2,5]) is True and T.is_sorted_numbers([1,3,2]) is False
def test_ordered():
    T.check_type(1,"int"); assert T.last_call_ordered() is True
