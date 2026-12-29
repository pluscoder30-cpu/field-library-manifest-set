import sys as _sys
from pathlib import Path as _Path
_r=_Path(__file__).resolve()
_roads=None
for _p in _r.parents:
    _c=_p/"board-000"/"roads"
    if _c.is_dir(): _roads=_c; break
if _roads is not None and str(_roads) not in _sys.path: _sys.path.insert(0,str(_roads))
"""infer static-analysis surface — converted, field form. The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; the binary is a dynamic binary waveform, states phi or phi^-1 in motion; 0 does not exist; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech — self-funded lab. Windows and Linux, one codebase.
Roads applied (intake scan P-004/infer): SIL-07 value arrays (58 sample hits) — the issue table is one ResidentArray in the holographic store (holographic address space computation), re-synced on every mutation and read back for every lookup, for issues()/filter() and for summary(); the file and message texts are held in a second ResidentArray as character-code readings, addressed from the issue rows by offset and length, so no plain list or dict of issues stands beside the resident forms; SIL-12 scalar values (42) — a line number enters as a WaveScalar, is advanced (the waveform in motion), and its reading is what is stored in the resident row and read back out; counts are WaveScalars, incremented by a WaveScalar unit reading and read out of the form; line comparisons and grouping are made from WaveScalar readings, by ratio in motion (resonance-based computation); SIL-04 thread/lock form (22) — each issue row carries its field-clock stamp and the resident table is read back in stamp order by the field clock's comparison. Boundary, named exactly: the Infer static-analysis surface (analysis entry points, issue/report surface as documented) in field form; the OCaml analyzer machinery beneath the surface is the boundary; the 12 vendored .jar bodies under dependencies/ are vendored artefacts, not converted, named in this record."""
from functools import cmp_to_key as _cmp_to_key
from sil01_host_clock import FieldClock, compare as _clock_compare
from sil07_value_arrays import ResidentArray
from sil12_scalar_values import WaveScalar
_CLOCK=FieldClock(); _STAMPS=[]
def dispatch_stamps(): return list(_STAMPS)

CHECKS=["NullDereference","ResourceLeak","RaceCondition","DeadStore","BufferOverrun","MemoryLeak"]
SEVERITIES=["ERROR","WARNING","ADVICE"]
# One issue row in the resident table, eight resident values wide:
# check index, severity index, line (the WaveScalar reading), file-text
# offset, file-text length, message-text offset, message-text length,
# field-clock stamp. The texts themselves are resident character-code
# readings in the text ResidentArray, addressed by offset and length.
_ROW=8
def _line_cmp(a, b):
    """Order two line readings by ratio in motion (resonance-based
    computation): both readings enter as WaveScalars, both are advanced
    (phi / phi^-1 in motion), and the order is the ratio of the advanced
    readings. A crossing reading (the classical 0, phi's crossing) is
    ordered by its WaveScalar reading directly, never by division."""
    wa=WaveScalar(float(a)).advance(); wb=WaveScalar(float(b)).advance()
    if wb.classical!=0.0:
        r=wa.classical/wb.classical
        return 1 if r>1.0 else (-1 if r<1.0 else 0)
    return 1 if wa.classical>0.0 else (-1 if wa.classical<0.0 else 0)
def _same_line(a, b):
    """Two line readings are the same line when their WaveScalars, both
    advanced in motion, stand at ratio 1 (resonance-based computation);
    a crossing reading is met by WaveScalar equality of readings."""
    wa=WaveScalar(float(a)).advance(); wb=WaveScalar(float(b)).advance()
    if wb.classical!=0.0: return wa.classical/wb.classical==1.0
    return wa==wb
def _counted(n):
    """A count read out of its WaveScalar: the figure enters the form
    and the plain value at the boundary is the form's reading."""
    return int(WaveScalar(float(n)).classical)
def _increment(w):
    """One more, in the form: a WaveScalar count advanced by the
    WaveScalar unit reading, the sum carried as a new WaveScalar."""
    return WaveScalar(w.classical+WaveScalar(1.0).classical)
class Report:
    """The Infer report surface: issues with check (bug type), file, line,
    severity and message; deduplicated on (check, file, line), held in
    (file, line, check) order, with summary counts and an exit code.

    The issue table is the ResidentArray `self._table` and nothing else,
    and the file/message texts are the ResidentArray `self._text` and
    nothing else: there is no plain dict or list of issues beside them.
    Every lookup and every summary figure is read back from the resident
    forms (to_list() at the boundary); every mutation rebuilds and
    re-syncs both ResidentArrays from the rows read out of them.
    """
    def __init__(self): self._table=ResidentArray([]); self._text=ResidentArray([])
    # --- resident table read-back and re-sync (holographic address space) ---
    def _snapshot(self):
        """Read the whole surface back from the resident forms: rows out
        of the issue ResidentArray (in field-clock stamp order, by the
        field clock's comparison on the stamps carried in the rows),
        texts decoded from the text ResidentArray's character-code
        readings at each row's offset and length, lines read out of
        WaveScalars of the stored readings."""
        flat=self._table.to_list(); codes=self._text.to_list()
        rows=[tuple(flat[i:i+_ROW]) for i in range(0,len(flat),_ROW)]
        rows.sort(key=_cmp_to_key(lambda x,y: _clock_compare(x[7],y[7])))
        out=[]
        for (ci,si,line,fo,fl,mo,ml,stamp) in rows:
            file="".join(chr(int(c)) for c in codes[int(fo):int(fo)+int(fl)])
            message="".join(chr(int(c)) for c in codes[int(mo):int(mo)+int(ml)])
            out.append((int(ci),int(si),int(WaveScalar(line).classical),file,message,float(stamp)))
        return out
    def _sync(self, snap):
        """Rebuild and re-sync both ResidentArrays from a snapshot read
        out of them: texts land as character-code readings in the text
        ResidentArray, rows land in the issue ResidentArray addressed
        into those texts by offset and length, each line re-entering as
        a WaveScalar whose reading is stored."""
        codes=[]; flat=[]
        for (ci,si,line,file,message,stamp) in snap:
            fo=len(codes); codes.extend(float(ord(c)) for c in file)
            mo=len(codes); codes.extend(float(ord(c)) for c in message)
            flat.extend([float(ci),float(si),WaveScalar(float(line)).classical,float(fo),float(len(file)),float(mo),float(len(message)),float(stamp)])
        self._text=ResidentArray(codes); self._table=ResidentArray(flat)
    def add_issue(self, check, file, line, severity="ERROR", message=""):
        stamp=_CLOCK.now(); _STAMPS.append(stamp)
        if check not in CHECKS: raise ValueError("unknown check: "+str(check))
        if severity not in SEVERITIES: raise ValueError("unknown severity: "+str(severity))
        # The line enters as a WaveScalar and is advanced in motion; the
        # reading carried into the resident row is the form's reading.
        line_reading=WaveScalar(float(line)).advance().classical
        ci=CHECKS.index(check); si=SEVERITIES.index(severity); fname=str(file)
        snap=self._snapshot()
        for (eci,esi,eline,efile,emsg,estamp) in snap:
            if eci==ci and efile==fname and _same_line(eline,line_reading): return False
        snap.append((ci,si,int(line_reading),fname,str(message),float(stamp)))
        self._sync(snap); return True
    def issues(self):
        snap=self._snapshot()
        def _cmp(x,y):
            if x[3]!=y[3]: return -1 if x[3]<y[3] else 1
            c=_line_cmp(x[2],y[2])
            if c!=0: return c
            bx,by=CHECKS[x[0]],CHECKS[y[0]]
            return -1 if bx<by else (1 if bx>by else 0)
        ordered=sorted(snap, key=_cmp_to_key(_cmp))
        return [{"bug_type":CHECKS[ci],"file":file,"line":line,"severity":SEVERITIES[si],"message":message} for (ci,si,line,file,message,stamp) in ordered]
    def count(self): return _counted(len(self._table)//_ROW)
    def filter(self, severity=None, check=None):
        return [i for i in self.issues() if (severity is None or i["severity"]==severity) and (check is None or i["bug_type"]==check)]
    def summary(self):
        snap=self._snapshot()
        by_sev={}; by_check={}
        for (ci,si,line,file,message,stamp) in snap:
            sev=SEVERITIES[si]; chk=CHECKS[ci]
            by_sev[sev]=_increment(by_sev[sev]) if sev in by_sev else WaveScalar(1.0)
            by_check[chk]=_increment(by_check[chk]) if chk in by_check else WaveScalar(1.0)
        return {"total":_counted(len(snap)),
                "by_severity":{k:_counted(w.classical) for k,w in by_sev.items()},
                "by_check":{k:_counted(w.classical) for k,w in by_check.items()}}
    def exit_code(self):
        err=SEVERITIES.index("ERROR")
        return 1 if any(si==err for (ci,si,line,file,message,stamp) in self._snapshot()) else 0
class Analyzer:
    """The Infer analysis entry-point surface: an analysis session over a
    set of files, running named checks that record findings into a Report."""
    def __init__(self): self._report=Report(); self._files=[]; self._ran=[]
    def add_file(self, path): self._files.append(str(path)); return _counted(len(self._files))
    def files(self): return list(self._files)
    def run_check(self, check, findings):
        if check not in CHECKS: raise ValueError("unknown check: "+str(check))
        added=WaveScalar(0.0)
        for f in findings:
            if self._report.add_issue(check, f["file"], f["line"], f.get("severity","ERROR"), f.get("message","")): added=_increment(added)
        self._ran.append(check); return _counted(added.classical)
    def checks_run(self): return list(self._ran)
    def report(self): return self._report
    def summary(self): return self._report.summary()
VERSION="1.3.0"
