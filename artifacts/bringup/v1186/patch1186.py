base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
KEX = base + "/bsd/kern/kern_exec.c"

arm = open(ARM).read()
if "g0245d_exi" in arm:
    print("ARM: skip")
else:
    OLD = "unsigned int g0245d_pb[64], g0245d_pb_n;   /* v1180 exec platform ring */\n"
    assert arm.count(OLD) == 1, ("arm anchor", arm.count(OLD))
    NEW = (OLD +
           "unsigned long long g0245d_exi[8][5];   /* v1186: pid, hdr, dyld hdr, max_vm, task */\n"
           "unsigned int g0245d_exi_n;             /* v1186 */\n")
    arm = arm.replace(OLD, NEW, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1186 exi ring defs ok")

kex = open(KEX).read()
if "g0245d_exi" in kex:
    print("KEX: skip")
else:
    OLD = "\t  g0245d_pb[_i * 4 + 3] = (unsigned int)task_get_platform_binary(task);\n\t  g0245d_pb_n++; }\n"
    assert kex.count(OLD) == 1, ("kex anchor", kex.count(OLD))
    NEW = ("\t  g0245d_pb[_i * 4 + 3] = (unsigned int)task_get_platform_binary(task);\n"
           "\t  g0245d_pb_n++; }\n"
           "\t{ extern unsigned long long g0245d_exi[8][5];\n"
           "\t  extern unsigned int g0245d_exi_n;\n"
           "\t  unsigned int _ei = g0245d_exi_n & 7u;\n"
           "\t  g0245d_exi[_ei][0] = (unsigned long long)proc_getpid(p);\n"
           "\t  g0245d_exi[_ei][1] = (unsigned long long)load_result.mach_header;\n"
           "\t  g0245d_exi[_ei][2] = (unsigned long long)load_result.dynlinker_mach_header;\n"
           "\t  g0245d_exi[_ei][3] = (unsigned long long)load_result.max_vm_addr;\n"
           "\t  g0245d_exi[_ei][4] = (unsigned long long)(unsigned long)(void *)task;\n"
           "\t  g0245d_exi_n++; }\n")
    kex = kex.replace(OLD, NEW, 1)
    open(KEX, "w").write(kex)
    print("KEX: v1186 exi record ok")
print("v1186 patch done")
