import datetime, systemdfield as s
def mgr():
    m=s.new_manager()
    m.load_unit("network.target", unit_type="target")
    m.load_unit("db.service", after=["network.target"], service={"type":"simple","exec_start":"/bin/db","restart":"on-failure","watchdog_sec":30})
    m.load_unit("web.service", requires=["db.service"], after=["db.service"], service={"type":"simple","exec_start":"/bin/web","restart":"always"})
    return m
def test_unit_types_and_states():
    assert "timer" in s.UNIT_TYPES and "service" in s.UNIT_TYPES and len(s.UNIT_TYPES)==11
    m=mgr(); u=m.get_unit("web.service"); assert u.load_state=="loaded" and u.active_state=="inactive" and u.sub_state=="dead"
    assert m.list_units()==["db.service","network.target","web.service"]
def test_parse_unit_file():
    p=s.parse_unit_file("[Unit]\nDescription=Web\nRequires=db.service\nWants=cache.service\nAfter=network.target db.service\n[Service]\nType=notify\nRestart=always\nWatchdogSec=10\n[Timer]\nOnCalendar=daily\nPersistent=yes\n")
    assert p["Unit"]["requires"]==["db.service"] and p["Unit"]["wants"]==["cache.service"]
    assert p["Unit"]["after"]==["network.target","db.service"] and p["Service"]["Type"]=="notify" and p["Timer"]["OnCalendar"]=="daily"
def test_load_from_text():
    m=s.new_manager(); u=m.load_from_text("job.service","[Unit]\nDescription=Job\nAfter=network.target\n[Service]\nType=oneshot\nRemainAfterExit=yes\nRestart=no\n")
    assert u.description=="Job" and u.service["type"]=="oneshot" and u.service["remain_after_exit"] is True
    m.start("job.service"); assert u.active_state=="active" and u.sub_state=="exited"
def test_dependency_closure_and_order():
    m=mgr(); assert m.dependency_closure("web.service")==["db.service"]
    assert m.start_order(["web.service","db.service","network.target"])==["network.target","db.service","web.service"]
def test_ordering_cycle():
    m=s.new_manager(); m.load_unit("a.service", after=["b.service"]); m.load_unit("b.service", after=["a.service"])
    try: m.start_order(["a.service","b.service"]); assert False
    except ValueError: pass
def test_start_stop_lifecycle():
    m=mgr(); assert m.start("web.service")=="active"
    assert m.get_unit("db.service").active_state=="active" and m.get_unit("db.service").sub_state=="running"
    assert m.get_unit("web.service").start_count==1
    assert m.stop("web.service")=="inactive" and m.get_unit("web.service").sub_state=="dead"
    msgs=[e["message"] for e in m.journal.entries()]; assert "Started db.service." in msgs and "Stopped web.service." in msgs
def test_restart_and_fail_reset():
    m=mgr(); m.start("db.service"); assert m.restart("db.service")=="active" and m.get_unit("db.service").restart_count==1
    m.fail_unit("db.service"); assert m.get_unit("db.service").active_state=="failed"
    assert m.reset_failed("db.service")=="inactive"
def test_mask_enable():
    m=mgr(); assert m.enable("db.service") is True and m.is_enabled("db.service") is True
    assert m.disable("db.service") is False; m.mask("db.service"); assert m.get_unit("db.service").load_state=="masked"
    try: m.start("db.service"); assert False
    except RuntimeError: pass
    assert m.unmask("db.service")=="loaded"
def test_conflicts_stop():
    m=s.new_manager(); m.load_unit("a.service", conflicts=["b.service"]); m.load_unit("b.service")
    m.start("b.service"); m.start("a.service"); assert m.get_unit("b.service").active_state=="inactive"
def test_service_exit_policies():
    m=mgr(); m.start("db.service")
    assert m.service_exit("db.service", code=1)=="restart" and m.get_unit("db.service").restart_count==1
    assert m.service_exit("db.service", code=0)=="inactive" and m.get_unit("db.service").sub_state=="exited"
    m.start("web.service"); assert m.service_exit("web.service", code=0)=="restart"
    m.load_unit("plain.service", service={"type":"simple","restart":"no"}); m.start("plain.service")
    assert m.service_exit("plain.service", code=2)=="failed"
def test_watchdog():
    m=mgr(); m.start("db.service"); m.ping_watchdog("db.service", 100.0)
    assert m.check_watchdog("db.service", 120.0) is False
    assert m.check_watchdog("db.service", 131.0) is True and m.get_unit("db.service").sub_state=="watchdog"
def test_calendar_triggers():
    base=datetime.datetime(2026,1,1,12,0,0)
    assert s.next_calendar_elapse("daily", base)==datetime.datetime(2026,1,2,0,0)
    assert s.next_calendar_elapse("hourly", base)==datetime.datetime(2026,1,1,13,0)
    assert s.next_calendar_elapse("*-*-* 04:30:00", base)==datetime.datetime(2026,1,2,4,30)
    assert s.next_calendar_elapse("Mon *-*-* 02:00:00", base)==datetime.datetime(2026,1,5,2,0)
    assert s.next_calendar_elapse("monthly", base)==datetime.datetime(2026,2,1,0,0)
def test_timer_triggers():
    m=s.new_manager(); u=m.load_from_text("backup.timer","[Timer]\nOnBootSec=60\nOnUnitActiveSec=3600\nOnCalendar=daily\nPersistent=yes\n")
    out=m.timer_triggers("backup.timer", boot_elapsed=10.0, unit_active_elapsed=100.0, now=datetime.datetime(2026,1,1,12,0))
    assert out["on_boot"]==70.0 and out["on_unit_active"]==3700.0 and out["on_calendar"]==datetime.datetime(2026,1,2,0,0)
    assert u.timer["persistent"] is True
def test_journal_order_and_match():
    j=s.Journal(); j.append("boot", unit="kernel", priority=6); j.append("started web", unit="web.service", priority=6, fields={"CODE":"x1"}); j.append("warn", unit="web.service", priority=4)
    assert [e["seq"] for e in j.entries()]==[1,2,3]
    assert len(j.match({"_SYSTEMD_UNIT":"web.service"}))==2
    assert len(j.match({"_SYSTEMD_UNIT":"web.service","PRIORITY":"4"}))==1
    assert len(j.match_any("PRIORITY",["4","6"]))==3 and len(j.match_any("_SYSTEMD_UNIT",["kernel"]))==1
def test_journal_cursor_and_retain():
    j=s.Journal()
    for i in range(5): j.append(f"m{i}")
    cur=j.cursor(j.entries()[1]); assert [e["seq"] for e in j.seek_cursor(cur)]==[3,4,5]
    assert j.retain(2)==3 and [e["seq"] for e in j.entries()]==[4,5]
def test_daemon_reload():
    m=mgr(); assert m.daemon_reload()==1 and m.daemon_reload()==2
