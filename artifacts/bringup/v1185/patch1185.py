import sys
base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
EXC = base + "/osfmk/kern/exception.c"
VMF = base + "/osfmk/vm/vm_fault.c"

# ---------- arm_init.c ----------
arm = open(ARM).read()
OLD_ARM = """unsigned long long g0245d_exc_pc4[4], g0245d_exc_lr4[4]; /* v1184 */
void
g0245d_rec_excpc(void *thp, unsigned int idx)
{
\tthread_t th = (thread_t)thp;
\tarm_saved_state_t *ss = th->machine.upcb;
\tif (ss != (arm_saved_state_t *)0) {
\t\tg0245d_exc_pc4[idx & 3u] = (unsigned long long)get_saved_state_pc(ss);
\t\tg0245d_exc_lr4[idx & 3u] = (unsigned long long)get_saved_state_lr(ss);
\t}
}
"""
NEW_ARM = """unsigned long long g0245d_exc_pc4[4], g0245d_exc_lr4[4]; /* v1184 */
unsigned long long g0245d_exc_x4[4][4], g0245d_exc_sp4[4], g0245d_exc_far4[4]; /* v1185 */
unsigned int g0245d_exc_esr4[4], g0245d_exc_exn4[4]; /* v1185 */
unsigned long long g0245d_vff_va4[4], g0245d_vff_pc4[4], g0245d_vff_lr4[4]; /* v1185 */
unsigned int g0245d_vff_kr4[4], g0245d_vff_tick4[4], g0245d_vff_ty4[4], g0245d_vff_n; /* v1185 */
void
g0245d_rec_excpc(void *thp, unsigned int idx)
{
\tthread_t th = (thread_t)thp;
\tarm_saved_state_t *ss = th->machine.upcb;
\tif (ss != (arm_saved_state_t *)0) {
\t\tg0245d_exc_pc4[idx & 3u] = (unsigned long long)get_saved_state_pc(ss);
\t\tg0245d_exc_lr4[idx & 3u] = (unsigned long long)get_saved_state_lr(ss);
\t\tg0245d_exc_sp4[idx & 3u] = (unsigned long long)get_saved_state_sp(ss);
\t\tg0245d_exc_x4[idx & 3u][0] = saved_state64(ss)->x[0];
\t\tg0245d_exc_x4[idx & 3u][1] = saved_state64(ss)->x[1];
\t\tg0245d_exc_x4[idx & 3u][2] = saved_state64(ss)->x[2];
\t\tg0245d_exc_x4[idx & 3u][3] = saved_state64(ss)->x[3];
\t\tg0245d_exc_far4[idx & 3u] = saved_state64(ss)->far;
\t\tg0245d_exc_esr4[idx & 3u] = saved_state64(ss)->esr;
\t\tg0245d_exc_exn4[idx & 3u] = saved_state64(ss)->exception;
\t}
}
void
g0245d_rec_vff(unsigned int idx)
{
\tthread_t th = current_thread();
\tarm_saved_state_t *ss = th ? th->machine.upcb : (arm_saved_state_t *)0;
\tif (ss != (arm_saved_state_t *)0) {
\t\tg0245d_vff_pc4[idx & 3u] = (unsigned long long)get_saved_state_pc(ss);
\t\tg0245d_vff_lr4[idx & 3u] = (unsigned long long)get_saved_state_lr(ss);
\t}
}
"""
if "g0245d_rec_vff" in arm:
    print("ARM: skip")
else:
    assert arm.count(OLD_ARM) == 1, ("arm anchor", arm.count(OLD_ARM))
    arm = arm.replace(OLD_ARM, NEW_ARM, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1185 exc regs + vff helper ok")

# ---------- vm_fault.c ----------
vmf = open(VMF).read()
if "g0245d_vff_n" in vmf:
    print("VMF: skip")
else:
    OLD_V = """\t\tDEBUG4K_FAULT("map %p original %p vaddr 0x%llx -> 0x%x\\n", map, original_map, (uint64_t)trace_real_vaddr, kr);
\t}

\treturn kr;
}
"""
    assert vmf.count(OLD_V) == 1, ("vmf anchor", vmf.count(OLD_V))
    NEW_V = """\t\tDEBUG4K_FAULT("map %p original %p vaddr 0x%llx -> 0x%x\\n", map, original_map, (uint64_t)trace_real_vaddr, kr);
\t}

\tif (kr != KERN_SUCCESS) { /* g0245d v1185: record failed faults */
\t\textern unsigned long long g0245d_vff_va4[4], g0245d_vff_pc4[4], g0245d_vff_lr4[4];
\t\textern unsigned int g0245d_vff_kr4[4], g0245d_vff_tick4[4], g0245d_vff_ty4[4], g0245d_vff_n;
\t\textern unsigned int g0245d_tick_raw;
\t\textern void g0245d_rec_vff(unsigned int);
\t\tunsigned int _fi = g0245d_vff_n & 3u;
\t\tg0245d_vff_n++;
\t\tg0245d_vff_va4[_fi] = (unsigned long long)vaddr;
\t\tg0245d_vff_kr4[_fi] = (unsigned int)kr;
\t\tg0245d_vff_tick4[_fi] = g0245d_tick_raw;
\t\tg0245d_vff_ty4[_fi] = (unsigned int)type_of_fault;
\t\tg0245d_vff_pc4[_fi] = 0;
\t\tg0245d_vff_lr4[_fi] = 0;
\t\tg0245d_rec_vff(_fi);
\t}

\treturn kr;
}
"""
    vmf = vmf.replace(OLD_V, NEW_V, 1)
    open(VMF, "w").write(vmf)
    print("VMF: v1185 vff ring ok")
print("v1185 patch done")
