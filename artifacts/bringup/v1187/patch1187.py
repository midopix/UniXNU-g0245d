base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
KEX = base + "/bsd/kern/kern_exec.c"
PIC = base + "/bsd/kern/proc_info.c"

arm = open(ARM).read()
if "g0245d_sdai" in arm:
    print("ARM: skip")
else:
    OLD = "unsigned int g0245d_exi_n;             /* v1186 */\n"
    assert arm.count(OLD) == 1, ("arm anchor", arm.count(OLD))
    NEW = (OLD +
           "unsigned long long g0245d_aii[8][3];   /* v1187: pid, all_image_info_addr, size */\n"
           "unsigned int g0245d_aii_n;             /* v1187 */\n"
           "unsigned long long g0245d_sdai[12];    /* v1187: set_dyld_images args + pre aii struct */\n"
           "unsigned int g0245d_sdai_n, g0245d_sdai_e; /* v1187 */\n")
    arm = arm.replace(OLD, NEW, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1187 aii/sdai ring defs ok")

kex = open(KEX).read()
if "g0245d_aii" in kex:
    print("KEX: skip")
else:
    OLD = "\t  g0245d_exi_n++; }\n"
    assert kex.count(OLD) == 1, ("kex anchor", kex.count(OLD))
    NEW = (OLD +
           "\t{ extern unsigned long long g0245d_aii[8][3];\n"
           "\t  extern unsigned int g0245d_aii_n;\n"
           "\t  unsigned int _ai = g0245d_aii_n & 7u;\n"
           "\t  g0245d_aii[_ai][0] = (unsigned long long)proc_getpid(p);\n"
           "\t  g0245d_aii[_ai][1] = (unsigned long long)load_result.all_image_info_addr;\n"
           "\t  g0245d_aii[_ai][2] = (unsigned long long)load_result.all_image_info_size;\n"
           "\t  g0245d_aii_n++; }\n")
    kex = kex.replace(OLD, NEW, 1)
    open(KEX, "w").write(kex)
    print("KEX: v1187 aii record ok")

pic = open(PIC).read()
if "g0245d_sdai" in pic:
    print("PIC: skip")
else:
    OLD = ("\ttask = proc_task(pself);\n"
           "\tif (task != TASK_NULL) {\n"
           "\t\t/* don't need to copyin the buffer. just setting the buffer range in the task struct */\n")
    assert pic.count(OLD) == 1, ("pic anchor", pic.count(OLD))
    NEW = ("\ttask = proc_task(pself);\n"
           "\tif (task != TASK_NULL) {\n"
           "\t\t{ extern unsigned long long g0245d_sdai[12];\n"
           "\t\t  extern unsigned int g0245d_sdai_n, g0245d_sdai_e;\n"
           "\t\t  unsigned long long _oa = (unsigned long long)task->all_image_info_addr;\n"
           "\t\t  g0245d_sdai[0] = (unsigned long long)buffer;\n"
           "\t\t  g0245d_sdai[1] = (unsigned long long)buffersize;\n"
           "\t\t  g0245d_sdai[2] = _oa;\n"
           "\t\t  g0245d_sdai[3] = (unsigned long long)task->all_image_info_size;\n"
           "\t\t  if (_oa != 0) {\n"
           "\t\t    int _cr = copyin((user_addr_t)_oa, (void *)(&g0245d_sdai[4]), 64);\n"
           "\t\t    g0245d_sdai_e = (unsigned int)(_cr & 0xffff);\n"
           "\t\t  } else { g0245d_sdai_e = 0xdead; }\n"
           "\t\t  g0245d_sdai_n++; }\n"
           "\t\t/* don't need to copyin the buffer. just setting the buffer range in the task struct */\n")
    pic = pic.replace(OLD, NEW, 1)
    open(PIC, "w").write(pic)
    print("PIC: v1187 set_dyld_images record ok")
print("v1187 patch done")
