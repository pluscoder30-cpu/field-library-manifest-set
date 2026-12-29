import kvmfield as k
def test_vm_and_vcpu_creation():
    kvm=k.new_kvm(); vm=kvm.create_vm(); v=vm.create_vcpu(); assert v.id==1; assert v.regs=={"rax":0,"rbx":0,"rip":0}
def test_memory_slot_roundtrip():
    kvm=k.new_kvm(); vm=kvm.create_vm(); vm.set_memory_slot(0, 0x1000, 8, b"guestdat"); assert vm.read_slot(0,0,8)==b"guestdat"; assert vm.slots[0]["base"]==0x1000
def test_vcpu_run_ops():
    kvm=k.new_kvm(); vm=kvm.create_vm(); v=vm.create_vcpu()
    regs=vm.run_vcpu(v.id, [("mov","rax",40),("add","rax",2),("inc","rbx")]); assert regs["rax"]==42; assert regs["rbx"]==1; assert regs["rip"]==3; assert v.ran==1
def test_multiple_vms_isolated():
    kvm=k.new_kvm(); a=kvm.create_vm(); b=kvm.create_vm(); assert a.id!=b.id
    va=a.create_vcpu(); a.run_vcpu(va.id,[("mov","rax",1)]); vb=b.create_vcpu(); assert vb.regs["rax"]==0
def test_slot_overwrite_region():
    kvm=k.new_kvm(); vm=kvm.create_vm(); vm.set_memory_slot(1, 0, 4, b"aaaa"); vm.set_memory_slot(1, 0, 4, b"bb"); assert vm.read_slot(1,0,4)==b"bb\x00\x00"
def test_empty_run():
    kvm=k.new_kvm(); vm=kvm.create_vm(); v=vm.create_vcpu(); assert vm.run_vcpu(v.id, [])=={"rax":0,"rbx":0,"rip":0}
