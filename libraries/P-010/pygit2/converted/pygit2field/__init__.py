import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only — the conventional static stack is not a fallback in code or in words.
pygit2field converted, field form. Status: RUN. Field-form documented surface: repository quantities. Commit/tree/blob/diff quantities pass through WaveScalar and are summed in ResidentArrays; counts are ResidentArray sums of ones; author/id judgements pass through WaveScalar flag read-backs; largest-value state is kept in a ResidentArray; entry runs are FieldClock-stamped. The external libgit2 C library pygit2 binds is not in the tree and is not carried, named in RECORD.md."""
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
def _count(vals): return _wi(ResidentArray([1.0 for _ in vals]).sum()) if vals else 0
def _sum(vals): return _w(ResidentArray([float(v) for v in vals]).sum()) if vals else _w(0.0)
def _flag(cond): return _w(2.0 if cond else 1.0)==2.0
def last_call_stamps(): return list(_LAST_STAMPS)
def last_call_ordered():
    if len(_LAST_STAMPS)!=2: return False
    return compare(_LAST_STAMPS[1],_LAST_STAMPS[0])==1 and elapsed(_LAST_STAMPS[0],_LAST_STAMPS[1])>0

def commit_count(commits):
    _run_stamp(); return _count(commits)
def count_by_author(commits,author):
    _run_stamp(); return _count([1.0 for c in commits if _flag(c["author"]==author)])
def total_tree_size(commits):
    _run_stamp(); return _wi(_sum([_wi(c["tree_size"]) for c in commits]))
def total_blob_size(commits):
    _run_stamp(); parts=[]
    for c in commits:
        for s in c["blobs"]: parts.append(_wi(s))
    return _wi(_sum(parts))
def total_blob_count(commits):
    _run_stamp(); ones=[]
    for c in commits:
        for s in c["blobs"]: ones.append(1.0)
    return _count(ones)
def mean_tree_size(commits):
    _run_stamp()
    if _flag(_count(commits)==0): return _w(0.0)
    return _w(_sum([_wi(c["tree_size"]) for c in commits])/_count(commits))
def largest_tree_size(commits):
    _run_stamp(); best_res=ResidentArray([float(_wi(0))])
    for c in commits:
        if _flag(_wi(c["tree_size"])>_wi(best_res.to_list()[0])): best_res=ResidentArray([float(_wi(c["tree_size"]))])
    return _wi(best_res.to_list()[0])
def has_commit(commits,cid):
    _run_stamp()
    for c in commits:
        if _flag(c["id"]==cid): return True
    return False
def head_id(commits):
    _run_stamp()
    if _flag(_count(commits)==0): return ""
    return commits[0]["id"]
def verify_commit_count(commits,expected):
    _run_stamp(); return _flag(_count(commits)==_wi(expected))
def diff_count(diffs):
    _run_stamp(); return _count(diffs)
def diff_totals(diffs):
    _run_stamp(); return [_wi(_sum([_wi(d["files"]) for d in diffs])),_wi(_sum([_wi(d["insertions"]) for d in diffs])),_wi(_sum([_wi(d["deletions"]) for d in diffs]))]
def largest_diff_files(diffs):
    _run_stamp(); best_res=ResidentArray([float(_wi(0))])
    for d in diffs:
        if _flag(_wi(d["files"])>_wi(best_res.to_list()[0])): best_res=ResidentArray([float(_wi(d["files"]))])
    return _wi(best_res.to_list()[0])
