# -*- coding: utf-8 -*-
# v1167: EINVAL in setup loop tail (file #1): either ubc_getobject()==NULL
# ("no memory object") or, with cs_system_enforcement() on, the per-mapping
# ubc_cs_is_range_codesigned() check fails (no cs_blob: our force-ok added none).
# g0245d_srg[8]: [0] stage (1=tail reached,2=no memobj,4=range check failed,5=file ok)
#  [1] mapping idx  [2] sms_file_offset  [3] sms_size  [4] cs_enforcement
#  [5] file_control lo  [6] file_size lo  [7] files fully processed
# PID1: range-codesigned check is forced true.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VU = T + "/bsd/vm/vm_unix.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_srg" not in a:
    old = "int g0245d_srf[8];"
    assert a.count(old) == 1, ("arm", a.count(old))
    a = a.replace(old, old + "\nint g0245d_srg[8];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_srg declared")
else:
    print("ARM: g0245d_srg present")

u = open(VU, "r", encoding="utf-8").read()
if "g0245d_srg[6] = (int)fs" in u:
    print("VU: already patched (v1167), skip")
else:
    old1 = "\t\tsrfmp->file_size = fs;\n"
    assert u.count(old1) == 1, ("vu1", u.count(old1))
    new1 = (old1 +
            "\t\t{ extern int g0245d_srg[8]; g0245d_srg[0] = 1;\n"
            "\t\t  g0245d_srg[6] = (int)fs;\n"
            "\t\t  g0245d_srg[4] = cs_system_enforcement() ? 1 : 0; }\n")
    u = u.replace(old1, new1)

    old2 = ("\t\tsrfmp->file_control = ubc_getobject(srfmp->vp, UBC_HOLDOBJECT);\n"
            "\t\tif (srfmp->file_control == MEMORY_OBJECT_CONTROL_NULL) {\n")
    assert u.count(old2) == 1, ("vu2", u.count(old2))
    new2 = ("\t\tsrfmp->file_control = ubc_getobject(srfmp->vp, UBC_HOLDOBJECT);\n"
            "\t\t{ extern int g0245d_srg[8]; g0245d_srg[5] = (int)(uintptr_t)srfmp->file_control; }\n"
            "\t\tif (srfmp->file_control == MEMORY_OBJECT_CONTROL_NULL) {\n"
            "\t\t\t{ extern int g0245d_srg[8]; g0245d_srg[0] = 2; }\n")
    u = u.replace(old2, new2)

    old3 = ("\t\t\t\tif (ubc_cs_is_range_codesigned(srfmp->vp,\n"
            "\t\t\t\t    srfmp->mappings[i].sms_file_offset,\n"
            "\t\t\t\t    srfmp->mappings[i].sms_size)) {\n")
    assert u.count(old3) == 1, ("vu3", u.count(old3))
    new3 = ("\t\t\t\tif (p->p_pid == 1 ||\n"
            "\t\t\t\t    ubc_cs_is_range_codesigned(srfmp->vp,\n"
            "\t\t\t\t    srfmp->mappings[i].sms_file_offset,\n"
            "\t\t\t\t    srfmp->mappings[i].sms_size)) {\n")
    u = u.replace(old3, new3)

    old4 = ("\t\t\t\terror = EINVAL;\n"
            "\t\t\t\tgoto done;\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t}\n"
            "done:\n"
            "\tif (error != 0) {\n")
    assert u.count(old4) == 1, ("vu4", u.count(old4))
    new4 = ("\t\t\t\t{ extern int g0245d_srg[8]; g0245d_srg[0] = 4; g0245d_srg[1] = (int)i;\n"
            "\t\t\t\t  g0245d_srg[2] = (int)srfmp->mappings[i].sms_file_offset;\n"
            "\t\t\t\t  g0245d_srg[3] = (int)srfmp->mappings[i].sms_size; }\n"
            "\t\t\t\terror = EINVAL;\n"
            "\t\t\t\tgoto done;\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\t\t{ extern int g0245d_srg[8]; g0245d_srg[0] = 5; g0245d_srg[7]++; }\n"
            "\t}\n"
            "done:\n"
            "\tif (error != 0) {\n")
    u = u.replace(old4, new4)
    open(VU, "w", encoding="utf-8").write(u)
    print("VU: applied v1167 srg probes + PID1 range-codesigned bypass")
print("PATCH1167 DONE")
