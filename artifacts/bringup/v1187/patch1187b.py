base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"
PIC = base + "/bsd/kern/proc_info.c"

arm = open(ARM).read()
if "g0245d_get_aii" in arm:
    print("ARM skip")
else:
    OLD = "unsigned int g0245d_sdai_n, g0245d_sdai_e; /* v1187 */\n"
    assert arm.count(OLD) == 1, arm.count(OLD)
    NEW = OLD + ("void g0245d_get_aii(void *tp, unsigned long long *a, unsigned long long *s)\n{\n"
                 "\ttask_t t = (task_t)tp;\n"
                 "\t*a = (unsigned long long)t->all_image_info_addr;\n"
                 "\t*s = (unsigned long long)t->all_image_info_size;\n}\n")
    arm = arm.replace(OLD, NEW, 1)
    open(ARM, "w").write(arm)
    print("ARM: g0245d_get_aii added")

pic = open(PIC).read()
if "g0245d_get_aii" in pic:
    print("PIC skip")
else:
    O1 = "\t\t  unsigned long long _oa = (unsigned long long)task->all_image_info_addr;\n"
    R1 = ("\t\t  unsigned long long _oa = 0, _os = 0;\n"
          "\t\t  { extern void g0245d_get_aii(void *, unsigned long long *, unsigned long long *);\n"
          "\t\t    g0245d_get_aii((void *)task, &_oa, &_os); }\n")
    assert pic.count(O1) == 1, pic.count(O1)
    pic = pic.replace(O1, R1, 1)
    O2 = "\t\t  g0245d_sdai[3] = (unsigned long long)task->all_image_info_size;\n"
    assert pic.count(O2) == 1
    pic = pic.replace(O2, "\t\t  g0245d_sdai[3] = _os;\n", 1)
    open(PIC, "w").write(pic)
    print("PIC: fixed")
print("v1187b done")
