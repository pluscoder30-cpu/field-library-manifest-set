import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
relational-algebra converted, field form. Status: RUN. CONCEPT-BUILT field-native Codd relational algebra. Calcite (entry 8, this board) named as priced concrete home, not ridden. A relation is a Relation: its numeric columns are held in kept ResidentArrays in the holographic store between calls, its rows are materialised only from resident readback, and every operator re-reads its inputs from those resident forms. Every returned count/sum passes through ResidentArray; every compared/returned numeric cell is a WaveScalar readback; selection/join predicates and set-operation judgements (dedup/intersect/difference membership) compare WaveScalar readings over resident-read values."""
import math

from sil01_host_clock import FieldClock, compare, elapsed
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK = FieldClock(); _STAMPS=[]; _LAST_STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)
def _stamp():
    s=_CLOCK.stamp(); _STAMPS.append(s); return s
def _run_stamp():
    global _LAST_STAMPS; _LAST_STAMPS=[_stamp(),_stamp()]; return _LAST_STAMPS
def _w(x): return WaveScalar(float(x)).classical
def _wi(x): return int(WaveScalar(float(x)).classical)
def _res(vals): return [_w(v) for v in ResidentArray([float(v) for v in vals]).to_list()]
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0


def _cell(v): return _w(v) if isinstance(v,(int,float)) else v
def _row(r): return [_cell(v) for v in r]
class Relation(dict):
    """A relation in field form: a dict {schema, rows} whose numeric columns
    are held resident in kept ResidentArrays (self._cols, holographic address
    space computation) between calls. The dict's rows are the materialised
    readback of those resident columns (plus structural string cells); no
    operator reads a numeric value from the materialised rows — each one
    re-reads the resident columns through _rows_of."""
    def __init__(self, schema, rows, cols):
        super().__init__(schema=list(schema), rows=rows)
        self._cols = cols
def _seat(schema, rows):
    """Pass a relation's columns through the field form and keep them resident.
    Each all-numeric column enters a ResidentArray and is read back through
    _res (ResidentArray readback, each value a WaveScalar reading); the kept
    ResidentArray is the column's resident form. Rows are materialised from
    that readback. Non-numeric (string) cells stay structural, named in the
    record's remainders."""
    rows=[list(r) for r in rows]
    width=len(rows[0]) if rows else len(schema)
    cols={}; readback={}
    for c in range(width):
        if rows and all(isinstance(r[c],(int,float)) for r in rows):
            arr=ResidentArray([float(r[c]) for r in rows])
            readback[c]=_res(arr.to_list()); cols[c]=arr
    materialised=[[readback[c][i] if c in cols else r[c] for c in range(width)] for i,r in enumerate(rows)]
    return Relation(schema, materialised, cols)
def _as_relation(rel):
    return rel if isinstance(rel, Relation) else _seat(rel["schema"], rel["rows"])
def _rows_of(rel):
    """Read a relation's rows back from its resident forms: numeric cells come
    from the kept ResidentArrays (to_list readback through _res/WaveScalar);
    only structural string cells come from the materialised skeleton."""
    rel=_as_relation(rel)
    readback={c: _res(arr.to_list()) for c, arr in rel._cols.items()}
    return [[readback[c][i] if c in readback else v for c, v in enumerate(r)] for i, r in enumerate(rel["rows"])]
def make_relation(schema, rows):
    _run_stamp(); return _seat(schema, rows)
def _cmp(a, op, b):
    if isinstance(a,(int,float)) and isinstance(b,(int,float)): a=_w(a); b=_w(b)
    return {"eq": a==b, "ne": a!=b, "lt": a<b, "le": a<=b, "gt": a>b, "ge": a>=b}[op]
def _cells_equal(x, y):
    if isinstance(x,(int,float)) and isinstance(y,(int,float)): return _cmp(x, "eq", y)
    return x==y
def _rows_equal(a, b):
    """Row-equality judgement on field-form readings: row widths compare as
    ResidentArray counts (_count) through _cmp, and each numeric cell pair
    compares through _cmp over WaveScalar readings of resident-read values.
    String-cell identity is structural, named in the record's remainders."""
    if not _cmp(_count(a), "eq", _count(b)): return False
    return all(_cells_equal(x, y) for x, y in zip(a, b))
def _contains(rows, r):
    for s in rows:
        if _rows_equal(r, s): return True
    return False
def select(rel, col, op, value):
    _run_stamp(); rel=_as_relation(rel); return _seat(rel["schema"], [r for r in _rows_of(rel) if _cmp(r[col], op, value)])
def project(rel, cols):
    _run_stamp(); rel=_as_relation(rel); return _seat([rel["schema"][c] for c in cols], [[r[c] for c in cols] for r in _rows_of(rel)])
def _dedup(rows):
    out=[]
    for r in rows:
        if not _contains(out, r): out.append(list(r))
    return out
def union(a,b):
    _run_stamp(); a=_as_relation(a); b=_as_relation(b); return _seat(a["schema"], _dedup(_rows_of(a)+_rows_of(b)))
def intersect(a,b):
    _run_stamp(); a=_as_relation(a); b=_as_relation(b); br=_rows_of(b); return _seat(a["schema"], _dedup([r for r in _rows_of(a) if _contains(br, r)]))
def difference(a,b):
    _run_stamp(); a=_as_relation(a); b=_as_relation(b); br=_rows_of(b); return _seat(a["schema"], [r for r in _rows_of(a) if not _contains(br, r)])
def cartesian(a,b):
    _run_stamp(); a=_as_relation(a); b=_as_relation(b); return _seat(list(a["schema"])+list(b["schema"]), [list(r)+list(s) for r in _rows_of(a) for s in _rows_of(b)])
def join_on(a,b,ca,cb):
    _run_stamp(); a=_as_relation(a); b=_as_relation(b); return _seat(list(a["schema"])+list(b["schema"]), [list(r)+list(s) for r in _rows_of(a) for s in _rows_of(b) if _cmp(r[ca],"eq",s[cb])])
def rename(rel, mapping):
    _run_stamp(); rel=_as_relation(rel); s=list(rel["schema"])
    for i,n in mapping.items(): s[int(i)]=n
    return _seat(s, _rows_of(rel))
def count_rows(rel):
    _run_stamp(); return _count(_rows_of(rel))
def sum_column(rel, col):
    _run_stamp(); rel=_as_relation(rel)
    if col in rel._cols: return _w(rel._cols[col].sum())
    return _sum([r[col] for r in _rows_of(rel)])
def distinct(rel):
    _run_stamp(); rel=_as_relation(rel); return _seat(rel["schema"], _dedup(_rows_of(rel)))
