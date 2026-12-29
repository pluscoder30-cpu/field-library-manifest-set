import pytest, qemufield as q

def make():
    m = q.Machine("pc", memory_mb=1)
    return m, q.Monitor(m)

def test_machine_types_and_version():
    names = [t["name"] for t in q.list_machine_types()]
    assert names == ["pc", "q35", "microvm", "none"]
    assert q.list_machine_types()[0]["is-default"] is True
    mon = q.Monitor(q.Machine("pc", memory_mb=1))
    assert mon.qmp("query-version") == {"return": {"qemu": {"major": 9, "minor": 1, "micro": 2}, "package": ""}}
    with pytest.raises(q.QemuError): q.Machine("no-such-machine")

def test_device_create_properties_and_duplicate():
    m, _ = make()
    d = m.create_device("e1000", "net0", mac="52:54:00:12:34:56", vlan=7)
    assert d.realized is False; assert d.realize() is True
    assert m.get_property("net0", "mac") == "52:54:00:12:34:56"
    assert m.get_property("net0", "vlan") == 7
    m.set_property("net0", "vlan", 9); assert m.get_property("net0", "vlan") == 9
    with pytest.raises(q.QemuError): m.create_device("virtio-net", "net0")
    with pytest.raises(q.QemuError): m.get_property("net0", "missing")
    with pytest.raises(q.QemuError): m.get_device("ghost")
    assert m.device_list() == [{"id": "net0", "type": "e1000",
        "props": {"mac": "52:54:00:12:34:56", "vlan": 9}, "realized": True}]
    assert m.remove_device("net0") is True; assert m.device_list() == []

def test_lifecycle_states_and_invalid_transitions():
    m, _ = make()
    assert m.state == "prelaunch" and m.running is False
    with pytest.raises(q.QemuError): m.pause()
    assert m.start() == "running" and m.running is True
    with pytest.raises(q.QemuError): m.start()
    assert m.pause() == "paused"; assert m.resume() == "running"
    assert m.reset() == "running" and m.reset_count == 1
    assert m.shutdown() == "shutdown"
    with pytest.raises(q.QemuError): m.shutdown()
    with pytest.raises(q.QemuError): m.reset()

def test_memory_region_read_write_values():
    r = q.MemoryRegion("test.ram", 4096)
    assert r.write(16, b"hello qemu") == 10
    assert r.read(16, 5) == b"hello"; assert r.read(0, 4) == b"\x00" * 4
    r.write_value(100, 4, 0xDEADBEEF); assert r.read_value(100, 4) == 0xDEADBEEF
    r.write_value(108, 8, 1234567890123); assert r.read_value(108, 8) == 1234567890123
    with pytest.raises(q.QemuError): r.read(4090, 16)
    with pytest.raises(q.QemuError): q.MemoryRegion("bad", 0)

def test_address_space_mapping_priority_and_unmap():
    space = q.AddressSpace("system")
    low = q.MemoryRegion("low", 1024); high = q.MemoryRegion("high", 256)
    low.write(0, b"L" * 16); high.write(0, b"H" * 16)
    space.map(low, 0, priority=0); space.map(high, 0, priority=1)
    assert space.read(0, 4) == b"HHHH"          # highest priority wins
    assert space.read(512, 4) == b"\x00" * 4     # only low reaches here
    assert space.mappings()[0]["region"] == "low"
    space.unmap(high); assert space.read(0, 4) == b"LLLL"
    with pytest.raises(q.QemuError): space.read(8192, 1)
    with pytest.raises(q.QemuError): space.write(1000, b"x" * 64)

def test_machine_ram_through_system_address_space():
    m, _ = make()
    assert m.write_memory(0x1000, b"guest-bytes") == 11
    assert m.read_memory(0x1000, 5) == b"guest"
    m.system_memory.write_value(0x2000, 4, 42)
    assert m.system_memory.read_value(0x2000, 4) == 42
    with pytest.raises(q.QemuError): m.read_memory(2 * 1024 * 1024, 1)

def test_block_image_info_formats_and_io():
    img = q.BlockImage("disk.qcow2", "qcow2", 10 * 1024 * 1024)
    info = img.info()
    assert info["format"] == "qcow2" and info["virtual-size"] == 10485760
    assert info["actual-size"] == 3 * 65536 and info["cluster-size"] == 65536
    assert img.write_block(4096, b"sector-data") == 11
    assert img.read_block(4096, 11) == b"sector-data"
    assert img.read_block(0, 4) == b"\x00" * 4
    assert img.info()["actual-size"] == 3 * 65536 + 11
    raw = q.BlockImage("disk.raw", "raw", 1024)
    assert raw.info()["actual-size"] == 0
    with pytest.raises(q.QemuError): q.BlockImage("x", "vmdk", 10)
    with pytest.raises(q.QemuError): img.write_block(10 * 1024 * 1024, b"x")

def test_block_resize_and_snapshots():
    img = q.BlockImage("d.qcow2", "qcow2", 8192)
    img.write_block(0, b"abcd")
    assert img.snapshot_create("snap1") == "snap1"
    img.snapshot_create("base")
    assert [s["name"] for s in img.snapshot_list()] == ["base", "snap1"]
    assert img.info()["snapshots"][1]["name"] == "snap1"
    assert img.snapshot_delete("base") is True
    with pytest.raises(q.QemuError): img.snapshot_delete("base")
    assert img.resize(4096) == 4096; assert img.info()["virtual-size"] == 4096

def test_qmp_query_surface():
    m, mon = make()
    m.create_device("ide-hd", "hd0", drive="disk0"); m.start()
    assert mon.qmp("query-status") == {"return": {"status": "running", "running": True, "singlestep": False}}
    assert mon.qmp("query-machines")["return"][1]["name"] == "q35"
    assert mon.qmp("query-kvm") == {"return": {"enabled": False, "present": False}}
    assert mon.qmp("query-memory") == {"return": {"size": 1024 * 1024}}
    assert mon.qmp("query-devices")["return"][0]["id"] == "hd0"
    err = mon.qmp("query-nope"); assert err["error"]["class"] == "CommandNotFound"
    assert mon.qmp("query-migrate") == {"return": {"status": "none", "total-time": 0, "downtime": 0}}

def test_qmp_control_commands_and_hmp():
    m, mon = make(); m.start()
    assert mon.qmp("stop") == {"return": {}}; assert m.state == "paused"
    assert mon.qmp("cont") == {"return": {}}; assert m.state == "running"
    assert mon.hmp("info status") == "VM status: running"
    assert mon.hmp("info version") == "9.1.2"
    assert mon.hmp("stop") == ""; assert mon.hmp("info status") == "VM status: paused"
    assert mon.hmp("cont") == ""
    assert mon.hmp("system_reset") == ""; assert m.reset_count == 1
    assert mon.hmp("bogus") == "Error: unknown command: bogus"
    assert mon.qmp("quit") == {"return": {}}; assert m.state == "shutdown"

def test_hmp_info_block_and_devices():
    m, mon = make()
    m.create_device("e1000", "net0"); m.attach_block(q.BlockImage("a.raw", "raw", 2048))
    assert mon.hmp("info block") == "a.raw: format=raw virtual-size=2048"
    assert mon.hmp("info devices") == "net0: type=e1000"
    assert mon.qmp("query-block")["return"][0]["filename"] == "a.raw"

def test_timers_fire_in_deadline_order():
    m, _ = make()
    m.create_timer("late", 3000); m.create_timer("early", 1000); m.create_timer("mid", 2000)
    assert m.advance_clock(1500) == ["early"]
    assert m.advance_clock(1500) == ["mid", "late"]
    assert m.advance_clock(100) == []
    assert m.virtual_time_ns == 3100
    assert m.timer_list() == [{"name": "early", "deadline": 1000, "fired": True},
                              {"name": "mid", "deadline": 2000, "fired": True},
                              {"name": "late", "deadline": 3000, "fired": True}]

def test_migration_save_restore_roundtrip():
    m, mon = make()
    m.create_device("e1000", "net0", vlan=3); m.get_device("net0").realize()
    m.write_memory(64, b"migratable-state")
    img = q.BlockImage("m.qcow2", "qcow2", 8192); img.write_block(0, b"disk!")
    img.snapshot_create("pre"); m.attach_block(img)
    m.start()
    data = m.save_state()
    assert m.migration_status() == {"status": "completed", "total-time": 0, "downtime": 0}
    assert m.migration_log == ["setup", "completed"]
    m2 = q.Machine("pc", memory_mb=1)
    assert m2.load_state(data) is True
    assert m2.device_list() == m.device_list()
    assert m2.read_memory(64, 10) == b"migratable"
    assert m2.state == "running"
    assert m2.block_list() == m.block_list()
    assert m2.migration_log == ["restored"]

def test_migration_digest_deterministic():
    m, _ = make(); m.write_memory(0, b"abc"); m.start()
    d1 = m.save_state(); d2 = m.save_state()
    assert d1 == d2
    assert m.state_digest(d1) == m.state_digest(d2)
    assert len(m.state_digest(d1)) == 64
    m.write_memory(0, b"xyz"); assert m.save_state() != d1

def test_none_machine_has_no_ram():
    m = q.Machine("none", memory_mb=0)
    mon = q.Monitor(m)
    assert mon.qmp("query-memory") == {"return": {"size": 0}}
    assert m.start() == "running"
    data = m.save_state(); m2 = q.Machine("none", memory_mb=0)
    assert m2.load_state(data) is True and m2.state == "running"
