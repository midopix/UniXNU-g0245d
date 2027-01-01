# -*- coding: utf-8 -*-
# v1161: instrument open1at() (the real openat ENOTDIR site) and add a rescue:
# for PID1, if the dirfd vnode is not VDIR, re-lookup the known dyld cache dir
# and swap it in so openat proceeds.
# vnprobe[2]=dvp v_type [3]=dvp lo32 [4]=dvp v_tag [5]=rescue hits [7]=open1 final err
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
VS = T + "/bsd/vfs/vfs_syscalls.c"

v = open(VS, "r", encoding="utf-8").read()
if "g0245d_vnprobe[5]++" not in v:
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
    new = ("\t\t\t{ extern int g0245d_vnprobe[8];\n"
           "\t\t\t  if (vfs_context_proc(ctx) != NULL &&\n"
           "\t\t\t      vfs_context_proc(ctx)->p_pid == 1 &&\n"
           "\t\t\t      vnode_vtype(dvp_at) != VDIR) {\n"
           "\t\t\t\tvnode_t dvp2 = NULLVP;\n"
           "\t\t\t\tg0245d_vnprobe[2] = (int)vnode_vtype(dvp_at);\n"
           "\t\t\t\tg0245d_vnprobe[3] = (int)(uintptr_t)dvp_at;\n"
           "\t\t\t\tg0245d_vnprobe[4] = (int)dvp_at->v_tag;\n"
           "\t\t\t\tif (vnode_lookup(\"/private/preboot/System/Library/Caches/com.apple.dyld\", 0, &dvp2, ctx) == 0 && dvp2 != NULLVP) {\n"
           "\t\t\t\t\tvnode_put(dvp_at);\n"
           "\t\t\t\t\tdvp_at = dvp2;\n"
           "\t\t\t\t\tg0245d_vnprobe[5]++;\n"
           "\t\t\t\t}\n"
           "\t\t\t  } }\n"
           "\t\t\tif (vnode_vtype(dvp_at) != VDIR) {\n"
           "\t\t\t\tvnode_put(dvp_at);\n"
           "\t\t\t\treturn ENOTDIR;\n"
           "\t\t\t}\n"
           "\n"
           "\t\t\tndp->ni_dvp = dvp_at;\n"
           "\t\t\tndp->ni_cnd.cn_flags |= USEDVP;\n"
           "\t\t\terror = open1(ctx, ndp, uflags, vap, fp_init, initarg,\n"
           "\t\t\t    retval, authfd);\n"
           "\t\t\t{ extern int g0245d_vnprobe[8];\n"
           "\t\t\t  if (vfs_context_proc(ctx) != NULL &&\n"
           "\t\t\t      vfs_context_proc(ctx)->p_pid == 1)\n"
           "\t\t\t\tg0245d_vnprobe[7] = error; }\n"
           "\t\t\tvnode_put(dvp_at);\n"
           "\t\t\treturn error;")
    assert v.count(old) == 1, ("vs", v.count(old))
    v = v.replace(old, new)
    open(VS, "w", encoding="utf-8").write(v)
print("vs ok")
print("PATCH1161 DONE")
