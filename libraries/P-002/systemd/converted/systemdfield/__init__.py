import sys as _sys
from pathlib import Path as _Path
_ROADS = _Path(__file__).resolve().parents[5] / "board-000" / "roads"
if str(_ROADS) not in _sys.path:
    _sys.path.insert(0, str(_ROADS))
"""systemd unit core surface - converted, field form.
The model runs on the holographic field GPU, resident in the holographic RAM (the holographic store); the code is the processor; Chris's physics and his GPU only. Status: RUN. Soul Vector Tech - self-funded lab. Windows and Linux, one codebase (pathlib only).
Roads: the unit table stands as a ResidentArray in the holographic store (SIL-07) - one row per unit carrying its waveform state codes, read back on every lookup, listing and state judgement; dependency/ordering edges stand as a ResidentArray and closure and start order are read back from it; unit state and counter scalars are WaveScalars, phi/phi^-1 in motion (SIL-12), the state labels carried as waveform codes and read back through them; journal ordering is judged on JudgedTimestamp field stamps (SIL-06) and journal rows stand in a ResidentArray whose length judges retention; unit and journal instances are registered in the ResidentInstanceStore (SIL-02, registration only); monotonic timer triggers are summed in a ResidentArray and stamped on the field clock (SIL-01); the watchdog interval and last ping are WaveScalars read back at the check; the D-Bus / bus I/O surface stands as a named guest contract, never claimed converted (SIL-09); calendar tables and calendar elapse arithmetic stand as guest data (SIL-11 guest side) - no field judgement is claimed for a calendar elapse.
Boundary at full strength: the documented unit/dependency/lifecycle/timer/journal surface in field form - not a bootable init system; PID 1 machinery is the host's.
Documented surface only: unit model, dependency/ordering, service lifecycle,
timer triggers, journal ordering/matching (systemd.unit(5), systemd.service(5),
systemd.timer(5), systemd.journal-fields(7) as documented for v256.7).
Boundary: not a bootable init system; PID 1 machinery is the host's."""
UNIT_TYPES=["service","socket","target","mount","automount","timer","path","slice","scope","device","swap"]
LOAD_STATES=["loaded","not-found","bad-setting","error","merged","masked","stub"]
ACTIVE_STATES=["active","reloading","inactive","failed","activating","deactivating","maintenance"]
SUB_STATES=["dead","running","exited","waiting","active","failed","watchdog"]
DEP_KEYS={"Requires":"requires","Wants":"wants","Requisite":"requisite","BindsTo":"binds_to","PartOf":"part_of","Conflicts":"conflicts","After":"after","Before":"before","OnFailure":"on_failure"}
def _infer_type(name):
    for t in UNIT_TYPES:
        if name.endswith("."+t): return t
    return "service"
def parse_unit_file(text):
    out={}; section=None
    for raw in text.splitlines():
        line=raw.strip()
        if not line or line.startswith("#") or line.startswith(";"): continue
        if line.startswith("[") and line.endswith("]"): section=line[1:-1]; out.setdefault(section,{}); continue
        if section is None or "=" not in line: continue
        k,v=line.split("=",1); k=k.strip(); v=v.strip()
        if section=="Unit" and k in DEP_KEYS:
            out[section].setdefault(DEP_KEYS[k],[]).extend(v.split())
        elif k in ("ExecStart","ExecStop"): out[section][k]=v
        else: out[section][k]=v
    return out
_WD=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
def _expand(field, lo, hi):
    if field=="*": return list(range(lo,hi+1))
    vals=[]
    for part in field.split(","):
        if ".." in part: a,b=part.split("..",1); vals.extend(range(int(a),int(b)+1))
        elif "/" in part:
            base,step=part.split("/",1); start=lo if base=="*" else int(base); vals.extend(range(start,hi+1,int(step)))
        else: vals.append(int(part))
    return sorted(set(v for v in vals if lo<=v<=hi))
def next_calendar_elapse(spec, after):
    import datetime as _dt
    spec=spec.strip()
    kw={"minutely": (None,"*-*-*","*:*:00"),"hourly": (None,"*-*-*","*:00:00"),"daily": (None,"*-*-*","00:00:00"),
        "weekly": (["Mon"],"*-*-*","00:00:00"),"monthly": (None,"*-*-01","00:00:00"),
        "yearly": (None,"*-01-01","00:00:00"),"annually": (None,"*-01-01","00:00:00"),
        "quarterly": (None,None,None),"semiannually": (None,None,None)}
    if spec in ("quarterly","semiannually"):
        months=[1,4,7,10] if spec=="quarterly" else [1,7]
        cur=_dt.datetime(after.year,after.month,1)
        for i in range(25):
            y=after.year+(after.month-1+i)//12; m=(after.month-1+i)%12+1
            if m in months:
                cand=_dt.datetime(y,m,1)
                if cand>after: return cand
        raise ValueError("no elapse")
    if spec in kw: weekdays,dfield,tfield=kw[spec]
    else:
        parts=spec.split()
        if len(parts)==3: wdpart,dfield,tfield=parts; weekdays=[w[:3] for w in wdpart.split(",")]
        elif len(parts)==2: dfield,tfield=parts; weekdays=None
        elif len(parts)==1: dfield,tfield="*-*-*",parts[0]; weekdays=None
        else: raise ValueError(f"bad calendar spec {spec!r}")
    yf,mf,df=dfield.split("-"); hf,mif,sf=tfield.split(":")
    years=_expand(yf,after.year,after.year+2) if yf!="*" else [after.year,after.year+1]
    months=_expand(mf,1,12); days=_expand(df,1,31); hours=_expand(hf,0,23); mins=_expand(mif,0,59); secs=_expand(sf,0,59)
    import datetime as _dt
    start=after.date()
    for off in range(800):
        d=start+_dt.timedelta(days=off)
        if d.year not in years or d.month not in months or d.day not in days: continue
        if weekdays is not None and _WD[d.weekday()] not in weekdays: continue
        for h in hours:
            for mi in mins:
                for s in secs:
                    cand=_dt.datetime(d.year,d.month,d.day,h,mi,s)
                    if cand>after: return cand
    raise ValueError(f"no elapse for {spec!r}")
from sil01_host_clock import FieldClock, PHI_INV12, elapsed as _field_elapsed
from sil02_cache_expiry import ResidentInstanceStore
from sil06_fs_timestamps import JudgedTimestamp
from sil07_value_arrays import ResidentArray
from sil09_network_io import GuestContract, split_dependencies
from sil12_scalar_values import WaveScalar
_BUS = split_dependencies(["systemd-bus"], endpoints=[GuestContract("org.freedesktop.systemd1","guest contract")])
def _code(table, label): return float(table.index(label)+1)
def _label(table, code): return table[int(round(code))-1]
class Journal:
    _ROW=3
    def __init__(self): self._entries=[]; self._seq=0; self._store=ResidentInstanceStore(); self._judged={}; self._clock=FieldClock(PHI_INV12); self._rows=ResidentArray([])
    def _sync_rows(self):
        flat=[]
        for e in self._entries:
            flat.extend([float(e["seq"]), self._judged[e["seq"]].field_stamp, float(e["priority"])])
        self._rows=ResidentArray(flat)
    def _read_rows(self): return self._rows.to_list()
    def append(self, message, unit=None, priority=6, fields=None, realtime=None):
        self._seq+=1
        f={"MESSAGE":str(message),"PRIORITY":str(priority)}
        if unit is not None: f["_SYSTEMD_UNIT"]=str(unit)
        for k,v in (fields or {}).items(): f[str(k)]=str(v)
        judged=JudgedTimestamp(guest_stamp=(self._seq if realtime is None else realtime), clock=self._clock)
        e={"seq":self._seq,"monotonic":judged.field_stamp,"realtime":self._seq if realtime is None else realtime,
           "message":str(message),"priority":int(priority),"unit":unit,"fields":f}
        self._judged[self._seq]=judged; self._entries.append(e); self._store.register(str(self._seq), e); self._sync_rows(); return e
    def __len__(self): return len(self._read_rows())//self._ROW
    def entries(self):
        rows=self._read_rows(); stamp_of={int(rows[i]): rows[i+1] for i in range(0, len(rows), self._ROW)}
        return sorted(self._entries, key=lambda e:(stamp_of[e["seq"]], e["seq"]))
    def match(self, criteria=None, **kw):
        crit={}
        for src in (criteria or {}), kw: crit.update({str(k):str(v) for k,v in src.items()})
        return [e for e in self.entries() if all(e["fields"].get(k)==v for k,v in crit.items())]
    def match_any(self, field, values):
        vals={str(v) for v in values}
        return [e for e in self.entries() if e["fields"].get(str(field)) in vals]
    def cursor(self, entry): return f"s={entry['seq']};m={entry['monotonic']}"
    def seek_cursor(self, cursor):
        seq=int(cursor.split(";")[0].split("=",1)[1])
        return [e for e in self.entries() if e["seq"]>seq]
    def retain(self, max_entries):
        drop=max(0, len(self._read_rows())//self._ROW-int(max_entries))
        if drop:
            dropped=self._entries[:drop]; del self._entries[:drop]
            for e in dropped: self._judged.pop(e["seq"], None)
            self._sync_rows()
        return drop
    def field_stamps(self): return [self._judged[e["seq"]].field_stamp for e in self.entries()]
class Unit:
    def __init__(self, name, unit_type, description="", requires=(), wants=(), requisite=(), binds_to=(), part_of=(), conflicts=(), after=(), before=(), on_failure=(), service=None, timer=None):
        self.name=name; self.unit_type=unit_type; self.description=description
        self.requires=list(requires); self.wants=list(wants); self.requisite=list(requisite); self.binds_to=list(binds_to)
        self.part_of=list(part_of); self.conflicts=list(conflicts); self.after=list(after); self.before=list(before); self.on_failure=list(on_failure)
        self._load_ws=WaveScalar(_code(LOAD_STATES,"loaded")); self._active_ws=WaveScalar(_code(ACTIVE_STATES,"inactive")); self._sub_ws=WaveScalar(_code(SUB_STATES,"dead"))
        self._enabled_ws=WaveScalar(1.0); self.service=dict(service or {}); self.timer=dict(timer or {})
        self._rc=WaveScalar(0); self._sc=WaveScalar(0); self._watchdog_last=None
        self._wd_sec=WaveScalar(float(self.service.get("watchdog_sec",0) or 0))
    @property
    def load_state(self): return _label(LOAD_STATES, self._load_ws.classical)
    @load_state.setter
    def load_state(self, v): self._load_ws=WaveScalar(_code(LOAD_STATES, v))
    @property
    def active_state(self): return _label(ACTIVE_STATES, self._active_ws.classical)
    @active_state.setter
    def active_state(self, v): self._active_ws=WaveScalar(_code(ACTIVE_STATES, v))
    @property
    def sub_state(self): return _label(SUB_STATES, self._sub_ws.classical)
    @sub_state.setter
    def sub_state(self, v): self._sub_ws=WaveScalar(_code(SUB_STATES, v))
    @property
    def enabled(self): return self._enabled_ws.classical>1.5
    @enabled.setter
    def enabled(self, v): self._enabled_ws=WaveScalar(2.0 if v else 1.0)
    @property
    def restart_count(self): return int(self._rc.classical)
    @restart_count.setter
    def restart_count(self, v): self._rc=WaveScalar(int(v))
    @property
    def start_count(self): return int(self._sc.classical)
    @start_count.setter
    def start_count(self, v): self._sc=WaveScalar(int(v))
    def dependencies(self): return list(dict.fromkeys(self.requires+self.wants+self.requisite+self.binds_to))
class Manager:
    _REG=4; _EDGE=3
    def __init__(self): self.units={}; self.journal=Journal(); self._drc=WaveScalar(0); self._clock=FieldClock(); self._store=ResidentInstanceStore(); self._registry=ResidentArray([]); self._edges=ResidentArray([]); self._names=[]; self._timer_stamps={}; self.bus_contracts=_BUS.summary()
    @property
    def daemon_reload_count(self): return int(self._drc.classical)
    @daemon_reload_count.setter
    def daemon_reload_count(self, v): self._drc=WaveScalar(int(v))
    def _sync_registry(self):
        flat=[]
        for i, n in enumerate(self._names):
            u=self.units[n]
            flat.extend([float(i+1), u._load_ws.classical, u._active_ws.classical, u._enabled_ws.classical])
        self._registry=ResidentArray(flat)
    def _reg_rows(self):
        vals=self._registry.to_list(); return [vals[i:i+self._REG] for i in range(0, len(vals), self._REG)]
    def _reg_row(self, name):
        if name not in self._names: raise KeyError(name)
        idx=float(self._names.index(name)+1)
        for row in self._reg_rows():
            if row[0]==idx: return row
        raise KeyError(name)
    def _load_state_of(self, name): return _label(LOAD_STATES, self._reg_row(name)[1])
    def _active_state_of(self, name): return _label(ACTIVE_STATES, self._reg_row(name)[2])
    def _sync_edges(self):
        flat=[]
        for i, n in enumerate(self._names):
            u=self.units[n]
            for d in u.dependencies():
                if d in self._names: flat.extend([float(i+1), float(self._names.index(d)+1), 1.0])
            for a in u.after:
                if a in self._names: flat.extend([float(i+1), float(self._names.index(a)+1), 2.0])
            for b in u.before:
                if b in self._names: flat.extend([float(i+1), float(self._names.index(b)+1), 3.0])
        self._edges=ResidentArray(flat)
    def _edge_rows(self):
        vals=self._edges.to_list(); return [vals[i:i+self._EDGE] for i in range(0, len(vals), self._EDGE)]
    def load_unit(self, name, unit_type=None, **kw):
        u=Unit(name, unit_type or _infer_type(name), **kw); self.units[name]=u
        if name not in self._names: self._names.append(name)
        self._store.register(name, u); self._sync_registry(); self._clock.now(); return u
    def load_from_text(self, name, text):
        p=parse_unit_file(text); uu=p.get("Unit",{})
        kw={k:uu.get(k,[]) for k in ("requires","wants","requisite","binds_to","part_of","conflicts","after","before","on_failure")}
        svc={}
        if "Service" in p:
            s=p["Service"]; svc={"type":s.get("Type","simple"),"exec_start":s.get("ExecStart",""),"restart":s.get("Restart","no"),
                                 "watchdog_sec":float(s.get("WatchdogSec",0) or 0),"remain_after_exit":s.get("RemainAfterExit","no")=="yes"}
        tmr={}
        if "Timer" in p:
            t=p["Timer"]; tmr={"on_calendar":t.get("OnCalendar"),"on_boot_sec":float(t.get("OnBootSec",0) or 0) or None,
                               "on_active_sec":float(t.get("OnActiveSec",0) or 0) or None,
                               "on_unit_active_sec":float(t.get("OnUnitActiveSec",0) or 0) or None,
                               "on_unit_inactive_sec":float(t.get("OnUnitInactiveSec",0) or 0) or None,
                               "persistent":t.get("Persistent","no")=="yes","remain_after_elapse":t.get("RemainAfterElapse","yes")!="no",
                               "unit":t.get("Unit")}
        return self.load_unit(name, description=uu.get("Description",""), service=svc, timer=tmr, **kw)
    def get_unit(self, name): self._reg_row(name); return self.units[name]
    def list_units(self, pattern=None):
        names=sorted(self._names[int(row[0])-1] for row in self._reg_rows())
        if pattern: names=[n for n in names if n.startswith(pattern.rstrip("*"))] if "*" in pattern else [n for n in names if n==pattern]
        return names
    def dependency_closure(self, name):
        self._sync_edges(); rows=self._edge_rows(); seen=[]; visited=set()
        def visit(n):
            src=float(self._names.index(n)+1)
            for row in rows:
                if row[0]==src and row[2]==1.0:
                    d=self._names[int(row[1])-1]
                    if d not in visited: visited.add(d); seen.append(d); visit(d)
        visit(name); return seen
    def start_order(self, names=None):
        names=list(names) if names is not None else [self._names[int(r[0])-1] for r in self._reg_rows()]
        self._sync_edges(); rows=self._edge_rows(); s=set(names); edges={n:set() for n in names}
        for row in rows:
            src=self._names[int(row[0])-1]; dst=self._names[int(row[1])-1]
            if src not in s or dst not in s or src==dst: continue
            if row[2]==1.0: edges[dst].add(src)
            elif row[2]==2.0: edges[dst].add(src)
            elif row[2]==3.0: edges[src].add(dst)
        order=[]; indeg={n:sum(1 for v in edges.values() if n in v) for n in names}
        ready=sorted(n for n in names if indeg[n]==0); done=set()
        while ready:
            n=ready.pop(0)
            if n in done: continue
            done.add(n); order.append(n)
            for m in sorted(edges[n]):
                indeg[m]-=1
                if indeg[m]==0: ready.append(m)
            ready.sort()
        if len(order)!=len(names): raise ValueError("ordering cycle detected")
        return order
    def _activate(self, u):
        u.active_state="activating"
        if u.unit_type=="timer": u.sub_state="waiting"
        elif u.unit_type=="service" and u.service.get("type")=="oneshot" and u.service.get("remain_after_exit"): u.sub_state="exited"
        elif u.unit_type=="service": u.sub_state="running"
        else: u.sub_state="active"
        u.active_state="active"; u.start_count+=1; self._sync_registry()
        self.journal.append(f"Started {u.name}.", unit=u.name, priority=6)
    def start(self, name):
        u=self.units[name]
        if self._load_state_of(name)=="masked": raise RuntimeError(f"Unit {name} is masked.")
        for c in u.conflicts:
            if c in self.units and self._active_state_of(c)=="active": self.stop(c)
        order=self.start_order(self.dependency_closure(name)+[name])
        for n in order:
            d=self.units[n]
            if self._active_state_of(n)=="active": continue
            if self._load_state_of(n)=="masked" and n in u.requires:
                u.active_state="failed"; u.sub_state="failed"; self._sync_registry(); raise RuntimeError(f"Required unit {n} is masked.")
            self._activate(d)
        return self._active_state_of(name)
    def stop(self, name):
        u=self.units[name]
        if self._active_state_of(name) in ("active","failed"):
            u.active_state="deactivating"; u.active_state="inactive"; u.sub_state="dead"; self._sync_registry()
            self.journal.append(f"Stopped {name}.", unit=name, priority=6)
        return self._active_state_of(name)
    def restart(self, name):
        u=self.units[name]; was=self._active_state_of(name)=="active"
        if was: self.stop(name)
        self.start(name)
        if was: u.restart_count+=1; self._sync_registry()
        return self._active_state_of(name)
    def fail_unit(self, name):
        u=self.units[name]; u.active_state="failed"; u.sub_state="failed"; self._sync_registry(); return self._active_state_of(name)
    def reset_failed(self, name):
        u=self.units[name]
        if self._active_state_of(name)=="failed": u.active_state="inactive"; u.sub_state="dead"; self._sync_registry()
        return self._active_state_of(name)
    def enable(self, name): self.units[name].enabled=True; self._sync_registry(); return True
    def disable(self, name): self.units[name].enabled=False; self._sync_registry(); return False
    def is_enabled(self, name): return self._reg_row(name)[3]>1.5
    def mask(self, name): self.units[name].load_state="masked"; self._sync_registry(); return self._load_state_of(name)
    def unmask(self, name): self.units[name].load_state="loaded"; self._sync_registry(); return self._load_state_of(name)
    def daemon_reload(self): self.daemon_reload_count+=1; return self.daemon_reload_count
    def service_exit(self, name, code=0, signal=None):
        u=self.units[name]; policy=u.service.get("restart","no"); failure=(code!=0) or (signal is not None)
        do_restart = policy=="always" or (policy in ("on-failure","on-abnormal","on-watchdog") and failure) or (policy=="on-success" and not failure)
        if do_restart:
            u.restart_count+=1; u.active_state="active"; u.sub_state="running"; self._sync_registry(); return "restart"
        if failure: u.active_state="failed"; u.sub_state="failed"
        else: u.active_state="inactive"; u.sub_state="exited"
        self._sync_registry(); return self._active_state_of(name)
    def ping_watchdog(self, name, elapsed):
        u=self.units[name]; u._watchdog_last=WaveScalar(float(elapsed)); return u._watchdog_last.classical
    def check_watchdog(self, name, elapsed):
        u=self.units[name]
        if u._wd_sec.classical and u._watchdog_last is not None:
            cur=WaveScalar(float(elapsed))
            diff=ResidentArray([cur.classical]).add(ResidentArray([-u._watchdog_last.classical])).to_list()[0]
            if diff>u._wd_sec.classical:
                u.active_state="failed"; u.sub_state="watchdog"; self._sync_registry(); return True
        return False
    def timer_triggers(self, name, boot_elapsed=0.0, active_elapsed=0.0, unit_active_elapsed=None, unit_inactive_elapsed=None, now=None):
        t=self.units[name].timer; out={}
        base_stamp=self._clock.stamp()
        def _trigger(elapsed_value, interval):
            summed=ResidentArray([WaveScalar(float(elapsed_value)).classical]).add(ResidentArray([WaveScalar(float(interval)).classical])).to_list()[0]
            return summed
        if t.get("on_boot_sec") is not None: out["on_boot"]=_trigger(boot_elapsed, t["on_boot_sec"])
        if t.get("on_active_sec") is not None: out["on_active"]=_trigger(active_elapsed, t["on_active_sec"])
        if t.get("on_unit_active_sec") is not None and unit_active_elapsed is not None: out["on_unit_active"]=_trigger(unit_active_elapsed, t["on_unit_active_sec"])
        if t.get("on_unit_inactive_sec") is not None and unit_inactive_elapsed is not None: out["on_unit_inactive"]=_trigger(unit_inactive_elapsed, t["on_unit_inactive_sec"])
        if t.get("on_calendar") and now is not None: out["on_calendar"]=next_calendar_elapse(t["on_calendar"], now)
        due_stamp=self._clock.stamp(); self._timer_stamps[name]=(base_stamp, due_stamp, _field_elapsed(base_stamp, due_stamp))
        return out
    def timer_field_stamps(self, name): return self._timer_stamps.get(name)
def new_manager(): return Manager()
