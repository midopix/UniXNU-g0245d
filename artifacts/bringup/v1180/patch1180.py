import sys
base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
KPROC = base + "/bsd/kern/kern_proc.c"
KEXEC = base + "/bsd/kern/kern_exec.c"
UBC = base + "/bsd/kern/ubc_subr.c"

arm = open(ARM).read()
if "g0245d_cso[64]" not in arm:
    OLD = "int g0245d_srm[8];"
    assert arm.count(OLD) == 1, ("arm anchor", arm.count(OLD))
    NEW = (OLD + "\n"
           "unsigned int g0245d_cso[64], g0245d_cso_n; /* v1180 csops ring */\n"
           "unsigned int g0245d_pb[64], g0245d_pb_n;   /* v1180 exec platform ring */\n"
           "unsigned int g0245d_csa[64], g0245d_csa_n; /* v1180 blob_add ring */")
    arm = arm.replace(OLD, NEW, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1180 ring defs ok")
else:
    print("ARM: skip")

kp = open(KPROC).read()
if "g0245d_cso_rec" not in kp:
    OLD = ("int\n"
           "csops(__unused proc_t p, struct csops_args *uap, __unused int32_t *retval)\n"
           "{\n"
           "\treturn csops_internal(uap->pid, uap->ops, uap->useraddr,\n"
           "\t           uap->usersize, USER_ADDR_NULL);\n"
           "}\n"
           "\n"
           "int\n"
           "csops_audittoken(__unused proc_t p, struct csops_audittoken_args *uap, __unused int32_t *retval)\n"
           "{\n"
           "\tif (uap->uaudittoken == USER_ADDR_NULL) {\n"
           "\t\treturn EINVAL;\n"
           "\t}\n"
           "\treturn csops_internal(uap->pid, uap->ops, uap->useraddr,\n"
           "\t           uap->usersize, uap->uaudittoken);\n"
           "}\n")
    assert kp.count(OLD) == 1, ("kproc anchor", kp.count(OLD))
    NEW = ("/* g0245d v1180: record every csops question launchd asks */\n"
           "static void\n"
           "g0245d_cso_rec(int ops, int pid, int err, unsigned int rf)\n"
           "{\n"
           "\textern unsigned int g0245d_cso[64], g0245d_cso_n;\n"
           "\tunsigned int i = g0245d_cso_n & 15;\n"
           "\tg0245d_cso[i * 4 + 0] = (unsigned int)ops;\n"
           "\tg0245d_cso[i * 4 + 1] = (unsigned int)pid;\n"
           "\tg0245d_cso[i * 4 + 2] = (unsigned int)err;\n"
           "\tg0245d_cso[i * 4 + 3] = rf;\n"
           "\tg0245d_cso_n++;\n"
           "}\n"
           "\n"
           "int\n"
           "csops(__unused proc_t p, struct csops_args *uap, __unused int32_t *retval)\n"
           "{\n"
           "\tint err;\n"
           "\tunsigned int rf = 0;\n"
           "\terr = csops_internal(uap->pid, uap->ops, uap->useraddr,\n"
           "\t           uap->usersize, USER_ADDR_NULL);\n"
           "\tif (uap->ops == 0 && uap->useraddr != USER_ADDR_NULL && err == 0) {\n"
           "\t\t(void) copyin(uap->useraddr, &rf, sizeof(rf));\n"
           "\t}\n"
           "\tg0245d_cso_rec(uap->ops, uap->pid, err, rf);\n"
           "\treturn err;\n"
           "}\n"
           "\n"
           "int\n"
           "csops_audittoken(__unused proc_t p, struct csops_audittoken_args *uap, __unused int32_t *retval)\n"
           "{\n"
           "\tint err;\n"
           "\tunsigned int rf = 0;\n"
           "\tif (uap->uaudittoken == USER_ADDR_NULL) {\n"
           "\t\treturn EINVAL;\n"
           "\t}\n"
           "\terr = csops_internal(uap->pid, uap->ops, uap->useraddr,\n"
           "\t           uap->usersize, uap->uaudittoken);\n"
           "\tif (uap->ops == 0 && uap->useraddr != USER_ADDR_NULL && err == 0) {\n"
           "\t\t(void) copyin(uap->useraddr, &rf, sizeof(rf));\n"
           "\t}\n"
           "\tg0245d_cso_rec(uap->ops, uap->pid, err, rf);\n"
           "\treturn err;\n"
           "}\n")
    kp = kp.replace(OLD, NEW, 1)
    open(KPROC, "w").write(kp)
    print("KPROC: v1180 csops ring ok")
else:
    print("KPROC: skip")

ke = open(KEXEC).read()
if "g0245d_pb[" in ke:
    print("KEXEC: skip")
else:
    OLD = ("\t{ extern void g0245d_phase(const char *);\n"
           "\t  g0245d_phase(\"v344 i platform\"); }\n")
    assert ke.count(OLD) == 1, ("kexec anchor", ke.count(OLD))
    NEW = (OLD +
           "\t{ extern unsigned int g0245d_pb[64], g0245d_pb_n;\n"
           "\t  unsigned int _i = g0245d_pb_n & 15;\n"
           "\t  g0245d_pb[_i * 4 + 0] = (unsigned int)proc_getpid(p);\n"
           "\t  g0245d_pb[_i * 4 + 1] = load_result.platform_binary ? 1u : 0u;\n"
           "\t  g0245d_pb[_i * 4 + 2] = (unsigned int)load_result.csflags;\n"
           "\t  g0245d_pb[_i * 4 + 3] = (unsigned int)task_get_platform_binary(task);\n"
           "\t  g0245d_pb_n++; }\n")
    ke = ke.replace(OLD, NEW, 1)
    open(KEXEC, "w").write(ke)
    print("KEXEC: v1180 pb ring ok")

ub = open(UBC).read()
if "g0245d_csa[" in ub:
    print("UBC: skip")
else:
    OLD = ("\nout:\n"
           "\tif (error) {\n"
           "\t\tif (error != EAGAIN) {\n"
           "\t\t\tprintf(\"check_signature[pid: %d]: error = %d\\n\", proc_getpid(current_proc()), error);\n")
    assert ub.count(OLD) == 1, ("ubc out anchor", ub.count(OLD))
    NEW = ("\nout:\n"
           "\t{ extern unsigned int g0245d_csa[64], g0245d_csa_n;\n"
           "\t  unsigned int _i = g0245d_csa_n & 15;\n"
           "\t  g0245d_csa[_i * 4 + 0] = (unsigned int)error;\n"
           "\t  g0245d_csa[_i * 4 + 1] = blob_ro ? 1u : 0u;\n"
           "\t  g0245d_csa[_i * 4 + 2] = (unsigned int)tmp_blob.csb_flags;\n"
           "\t  g0245d_csa[_i * 4 + 3] = (unsigned int)tmp_blob.csb_platform_binary;\n"
           "\t  g0245d_csa_n++; }\n"
           "\tif (error) {\n"
           "\t\tif (error != EAGAIN) {\n"
           "\t\t\tprintf(\"check_signature[pid: %d]: error = %d\\n\", proc_getpid(current_proc()), error);\n")
    ub = ub.replace(OLD, NEW, 1)
    open(UBC, "w").write(ub)
    print("UBC: v1180 csa ring ok")
print("v1180 patch done")
