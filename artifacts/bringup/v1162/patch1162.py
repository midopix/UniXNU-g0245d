# -*- coding: utf-8 -*-
# v1162: REALLY instrument open1at() (v1161's guard string matched the v1160
# nameiat probe and silently skipped). Unique anchor = open1at-only tail with
# "error = open1(ctx, ...)". Probe records dvp v_type/tag/ptr for every PID1
# openat; rescue swaps in a freshly looked-up cache dir vnode when not VDIR.
# vnprobe[2]=dvp v_type [3]=dvp lo32 [4]=dvp v_tag [5]=rescues [7]=open1 err
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
VS = T + "/bsd/vfs/vfs_syscalls.c"

v = open(VS, "r", encoding="utf-8").read()
MARK = "g0245d_vnprobe[7] = error;   /* v1162 open1at real probe */"
if MARK in v:
    print("VS: already patched (v1162), skip")
else:
    old = ("\t\t\tif (vnode_vtype(dvp_at) != VDIR) {\n"
           "\t\t\t\tvnode_put(dvp_at);\n"
           "\t\t\t\treturn ENOTDIR;\n"
           "\t\t\t}\n"
           "\n"
           "\t\t\tndp->ni_dvp = dvp_at;\n"
           "\t\t\tndp->ni_cnd.cn_flags |= USEDVP;\n"
           "\t\t\terror = open1(ctx, ndp, uflags, vap, fp_init, initarg,\n"
           "\t\t\t    retval, authfd);\n"
           "\t\t\tvnode_put(dvp_at);\n"
           "\t\t\treturn error;")
    head = ("\t\t\t{ extern int g0245d_vnprobe[8];\n"
            "\t\t\t  proc_t __p2 = vfs_context_proc(ctx);\n"
            "\t\t\t  if (__p2 != NULL && __p2->p_pid == 1) {\n"
            "\t\t\t\tg0245d_vnprobe[2] = (int)vnode_vtype(dvp_at);\n"
            "\t\t\t\tg0245d_vnprobe[3] = (int)(uintptr_t)dvp_at;\n"
            "\t\t\t\tg0245d_vnprobe[4] = (int)dvp_at->v_tag;\n"
            "\t\t\t\tif (vnode_vtype(dvp_at) != VDIR) {\n"
            "\t\t\t\t\tvnode_t dvp2 = NULLVP;\n"
            "\t\t\t\t\tif (vnode_lookup(\"/private/preboot/System/Library/Caches/com.apple.dyld\", 0, &dvp2, ctx) == 0 && dvp2 != NULLVP) {\n"
            "\t\t\t\t\t\tvnode_put(dvp_at);\n"
            "\t\t\t\t\t\tdvp_at = dvp2;\n"
            "\t\t\t\t\t\tg0245d_vnprobe[5]++;\n"
            "\t\t\t\t\t}\n"
            "\t\t\t\t}\n"
            "\t\t\t  }\n"
            "\t\t\t}\n")
    tail = ("\t\t\tndp->ni_dvp = dvp_at;\n"
            "\t\t\tndp->ni_cnd.cn_flags |= USEDVP;\n"
            "\t\t\terror = open1(ctx, ndp, uflags, vap, fp_init, initarg,\n"
            "\t\t\t    retval, authfd);\n"
            "\t\t\t{ extern int g0245d_vnprobe[8];\n"
            "\t\t\t  proc_t __p3 = vfs_context_proc(ctx);\n"
            "\t\t\t  if (__p3 != NULL && __p3->p_pid == 1) {\n"
            "\t\t\t\tg0245d_vnprobe[7] = error;   /* v1162 open1at real probe */\n"
            "\t\t\t  }\n"
            "\t\t\t}\n"
            "\t\t\tvnode_put(dvp_at);\n"
            "\t\t\treturn error;")
    chk = ("\t\t\tif (vnode_vtype(dvp_at) != VDIR) {\n"
           "\t\t\t\tvnode_put(dvp_at);\n"
           "\t\t\t\treturn ENOTDIR;\n"
           "\t\t\t}\n"
           "\n" + tail)
    n = v.count(old)
    print("VS: open1at anchor count =", n)
    assert n == 1, ("vs", n)
    v = v.replace(old, head + chk)
    open(VS, "w", encoding="utf-8").write(v)
    print("VS: applied v1162 open1at probe")
print("PATCH1162 DONE")
