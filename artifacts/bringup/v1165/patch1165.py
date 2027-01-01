# -*- coding: utf-8 -*-
# v1165: setup-loop EPERM inside shared_region_map_and_slide_setup:
# only remaining EPERM candidates are the per-file "FREAD" check and
# mac_file_check_mmap. g0245d_srf[8]:
#  [0] spare  [1] last fd seen  [2] fg_flag  [3] files processed
#  [4] FREAD-bypass marker(1)  [5] mac_file_check_mmap error
#  [6] mac bypass count  [7] v_type of last vp
# PID1: FREAD fail / mac mmap fail are logged and forced to continue.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VU = T + "/bsd/vm/vm_unix.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_srf" not in a:
    old = "int g0245d_srm[8];"
    assert a.count(old) == 1, ("arm", a.count(old))
    a = a.replace(old, old + "\nint g0245d_srf[8];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_srf declared")
else:
    print("ARM: g0245d_srf present")

u = open(VU, "r", encoding="utf-8").read()
if "g0245d_srf[4] = 1" in u:
    print("VU: already patched (v1165), skip")
else:
    oldA = ("\t\t/* we need at least read permission on the file */\n"
            "\t\tif (!(srfmp->fp->fp_glob->fg_flag & FREAD)) {\n"
            "\t\t\tSHARED_REGION_TRACE_ERROR(\n"
            "\t\t\t\t(\"shared_region: %p [%d(%s)] map: \"\n"
            "\t\t\t\t\"fd=%d not readable\\n\",\n"
            "\t\t\t\t(void *)VM_KERNEL_ADDRPERM(current_thread()),\n"
            "\t\t\t\tproc_getpid(p), p->p_comm, srfmp->fd));\n"
            "\t\t\terror = EPERM;\n"
            "\t\t\tgoto done;\n"
            "\t\t}\n"
            "\n"
            "\t\t/* get vnode from file structure */\n")
    assert u.count(oldA) == 1, ("vuA", u.count(oldA))
    newA = ("\t\t{ extern int g0245d_srf[8];\n"
            "\t\t  g0245d_srf[1] = (int)srfmp->fd;\n"
            "\t\t  g0245d_srf[2] = (int)srfmp->fp->fp_glob->fg_flag;\n"
            "\t\t  g0245d_srf[3]++; }\n"
            "\t\t/* we need at least read permission on the file */\n"
            "\t\tif (!(srfmp->fp->fp_glob->fg_flag & FREAD)) {\n"
            "\t\t\tif (p->p_pid == 1) {\n"
            "\t\t\t\textern int g0245d_srf[8];\n"
            "\t\t\t\tg0245d_srf[4] = 1;\n"
            "\t\t\t} else {\n"
            "\t\t\tSHARED_REGION_TRACE_ERROR(\n"
            "\t\t\t\t(\"shared_region: %p [%d(%s)] map: \"\n"
            "\t\t\t\t\"fd=%d not readable\\n\",\n"
            "\t\t\t\t(void *)VM_KERNEL_ADDRPERM(current_thread()),\n"
            "\t\t\t\tproc_getpid(p), p->p_comm, srfmp->fd));\n"
            "\t\t\terror = EPERM;\n"
            "\t\t\tgoto done;\n"
            "\t\t\t}\n"
            "\t\t}\n"
            "\n"
            "\t\t/* get vnode from file structure */\n")
    u = u.replace(oldA, newA)

    oldB = ("\t\t/* make sure the vnode is a regular file */\n"
            "\t\tif (srfmp->vp->v_type != VREG) {\n")
    assert u.count(oldB) == 1, ("vuB", u.count(oldB))
    newB = ("\t\t{ extern int g0245d_srf[8]; g0245d_srf[7] = (int)srfmp->vp->v_type; }\n"
            "\t\t/* make sure the vnode is a regular file */\n"
            "\t\tif (srfmp->vp->v_type != VREG) {\n")
    u = u.replace(oldB, newB)

    oldC = ("\t\terror = mac_file_check_mmap(vfs_context_ucred(vfs_context_current()),\n"
            "\t\t    srfmp->fp->fp_glob, VM_PROT_ALL, MAP_FILE | MAP_PRIVATE | MAP_FIXED, 0, &maxprot);\n"
            "\t\tif (error) {\n"
            "\t\t\tgoto done;\n"
            "\t\t}\n")
    assert u.count(oldC) == 1, ("vuC", u.count(oldC))
    newC = ("\t\terror = mac_file_check_mmap(vfs_context_ucred(vfs_context_current()),\n"
            "\t\t    srfmp->fp->fp_glob, VM_PROT_ALL, MAP_FILE | MAP_PRIVATE | MAP_FIXED, 0, &maxprot);\n"
            "\t\t{ extern int g0245d_srf[8];\n"
            "\t\t  if (error != 0) {\n"
            "\t\t\tg0245d_srf[5] = error;\n"
            "\t\t\tif (p->p_pid == 1) { g0245d_srf[6]++; error = 0; }\n"
            "\t\t  } }\n"
            "\t\tif (error) {\n"
            "\t\t\tgoto done;\n"
            "\t\t}\n")
    u = u.replace(oldC, newC)
    open(VU, "w", encoding="utf-8").write(u)
    print("VU: applied v1165 srf probes + PID1 force-continue")
print("PATCH1165 DONE")
