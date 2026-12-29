import math, entropyfield as E
S=["a","a","a","b","b","c"]
def test_frequencies(): assert E.count_frequencies(S)=={"a":3,"b":2,"c":1}
def test_probabilities():
 p=E.probabilities(S); assert abs(p["a"]-0.5)<1e-12 and abs(sum(p.values())-1.0)<1e-12
def test_entropy_uniform(): assert abs(E.shannon_entropy([0.5,0.5])-1.0)<1e-12
def test_entropy_of_symbols(): assert abs(E.entropy_of_symbols(S)-1.4591479170272448)<1e-9
def test_huffman_codes_prefix():
 c=E.build_huffman_codes(S); assert c["a"]=="0" and sorted(len(v) for v in c.values())==[1,2,2]
def test_code_lengths(): assert E.code_lengths(E.build_huffman_codes(S))=={"a":1,"b":2,"c":2}
def test_expected_length(): assert abs(E.expected_length(S)-1.5)<1e-12
def test_huffman_roundtrip():
 c=E.build_huffman_codes(S); bits=E.huffman_encode(S,c); assert E.huffman_decode(bits,c)==S
def test_huffman_encode_value(): assert E.huffman_encode(S)=="000111110"
def test_arithmetic_roundtrip():
 p=E.probabilities(S); r=E.arithmetic_encode(S,p); assert E.arithmetic_decode(r["value"],r["length"],p)==S
def test_arithmetic_interval():
 r=E.arithmetic_encode(["a"],E.probabilities(S)); assert abs(r["low"]-0.0)<1e-12 and abs(r["high"]-0.5)<1e-12
def test_codec_roundtrip():
 k=E.EntropyCodec(S); assert k.decode(k.encode())==S
def test_codec_arithmetic_roundtrip():
 k=E.EntropyCodec(S); r=k.encode_arithmetic(); assert k.decode_arithmetic(r["value"],r["length"])==S
def test_codec_stats():
 s=E.EntropyCodec(S).stats(); assert s["symbols"]==6 and s["distinct"]==3 and s["encoded_bits"]==9
def test_empty(): assert E.count_frequencies([])=={} and E.build_huffman_codes([])=={} and E.entropy_of_symbols([])==0.0
def test_single_symbol():
 k=E.EntropyCodec(["x","x"]); assert k.codes=={"x":"0"} and k.decode(k.encode())==["x","x"]
def test_table_digest_stable(): assert E.table_digest(S)==E.table_digest(list(reversed(S))) and len(E.table_digest(S))==64
def test_int_symbols():
 seq=[1,1,2,3,3,3]; c=E.build_huffman_codes(seq); assert E.huffman_decode(E.huffman_encode(seq,c),c)==seq
