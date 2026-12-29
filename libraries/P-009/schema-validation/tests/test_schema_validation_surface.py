import schemavalidationfield as S
PERSON={"type":"object","required":["name","age"],"properties":{"name":{"type":"string","min_length":2,"pattern":"^[A-Z]"},"age":{"type":"integer","minimum":0,"maximum":150},"tags":{"type":"array","items":{"type":"string"},"max_length":3},"address":{"type":"object","required":["city"],"properties":{"city":{"type":"string"}}}}}
def test_valid_person():
    r=S.validate({"name":"Ada","age":36,"tags":["a"],"address":{"city":"Paris"}},PERSON); assert r["valid"] is True and r["error_count"]==0 and r["errors"]==[]
def test_missing_required():
    r=S.validate({"age":36},PERSON); assert r["valid"] is False and r["error_count"]==1 and "missing required field 'name'" in r["errors"][0]
def test_type_mismatch():
    r=S.validate("x",{"type":"integer"}); assert r["errors"]==["$: expected integer"]
def test_number_accepts_int_and_float():
    assert S.is_valid(3,{"type":"number"}) is True and S.is_valid(3.5,{"type":"number"}) is True and S.is_valid(True,{"type":"number"}) is False
def test_range_in_schema():
    assert S.validate(200,{"type":"integer","maximum":150})["errors"]==["$: above maximum 150"]
    assert S.validate(-1,{"type":"integer","minimum":0})["errors"]==["$: below minimum 0"]
def test_pattern_in_schema():
    r=S.validate({"name":"ada","age":1},PERSON); assert any("does not match pattern" in e for e in r["errors"])
def test_length_in_schema():
    assert S.validate("a",{"type":"string","min_length":2})["error_count"]==1
    assert S.validate([1,2,3,4],{"type":"array","max_length":3})["error_count"]==1
def test_nested_object():
    r=S.validate({"name":"Ada","age":1,"address":{}},PERSON); assert any("address" in e and "city" in e for e in r["errors"])
def test_array_items():
    r=S.validate({"name":"Ada","age":1,"tags":["ok",5]},PERSON); assert any("tags[1]" in e for e in r["errors"])
def test_enum():
    assert S.is_valid("red",{"enum":["red","blue"]}) is True and S.is_valid("green",{"enum":["red","blue"]}) is False
def test_check_required():
    assert S.check_required({"a":1},["a","b","c"])=={"missing":["b","c"],"missing_count":2}
def test_range_check_fn():
    assert S.range_check(5,0,10) is True and S.range_check(11,0,10) is False and S.range_check(-1,0,None) is False
def test_pattern_and_length_fns():
    assert S.pattern_match("abc123",r"\d+") is True and S.pattern_match("abc",r"^\d+$") is False
    assert S.length_check("abcd",2,5) is True and S.length_check("a",2,5) is False
def test_count_errors_and_depth():
    assert S.count_errors(["a","b","c"])==3 and S.schema_depth({"type":"string"})==1 and S.schema_depth(PERSON)==3
def test_type_name():
    assert S.type_name(True)=="boolean" and S.type_name(1)=="integer" and S.type_name(1.5)=="number" and S.type_name([])=="array" and S.type_name(None)=="null"
def test_validator_class_state():
    v=S.Validator(PERSON); v.validate({"age":1}); r=v.validate({"name":"Ada","age":1})
    assert v.validation_count()==2 and v.last_error_count()==0 and r["valid"] is True
def test_call_stamps_ordered():
    S.validate(1,{"type":"integer"}); assert S.last_call_ordered() is True and len(S.last_call_stamps())==2
