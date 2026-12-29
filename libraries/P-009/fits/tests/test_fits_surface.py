
import fitsfield as F
def test_card_length(): assert len(F.format_card("SIMPLE",True))==80
def test_card_int(): assert F.format_card("BITPIX",16)[10:].strip()=="16"
def test_write_block_multiple():
    b=F.write_fits([1,2,3]); assert len(b)%2880==0 and len(b)==5760
def test_roundtrip():
    cards,data=F.read_fits(F.write_fits([10,-20,30,0])); assert data==[10,-20,30,0]
def test_header_cards():
    cards,data=F.read_fits(F.write_fits([1])); assert cards["SIMPLE"] is True and cards["BITPIX"]==16 and cards["NAXIS1"]==1
def test_extra_card():
    cards,data=F.read_fits(F.write_fits([5],{"OBJECT":"TEST"})); assert cards["OBJECT"]=="TEST"
def test_empty_data():
    cards,data=F.read_fits(F.write_fits([])); assert data==[] and cards["NAXIS1"]==0
def test_pixel_count(): assert F.pixel_count([1,2,3])==3
def test_checksum(): assert F.data_checksum([1,2,3])==6.0
def test_header_size(): assert F.header_size(F.write_fits([1,2]))==2880
def test_negative_values():
    cards,data=F.read_fits(F.write_fits([-32768,32767])); assert data==[-32768,32767]
def test_ordered():
    F.write_fits([1]); assert F.last_call_ordered() is True
