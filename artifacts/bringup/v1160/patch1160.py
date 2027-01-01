# -*- coding: utf-8 -*-
# v1160: vnprobe[8]  [0]=expected dir v_type(lookup) [1]=expected vp lo32
#        [2]=nameiat dvp v_type [3]=nameiat dvp lo32 [4]=nameiat dvp v_tag
#        [5]=nameiat hits [6]=expected dir v_tag
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
KE = T + "/bsd/kern/kern_exec.c"
VS = T + "/bsd/vfs/vfs_syscalls.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_vnprobe" not in s:
    anc = "int g0245d_vault[8]; /* v1159: close-vault for dyld cacheDirFD */"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nint g0245d_vnprobe[8]; /* v1160: vnode type probe for dirfd ENOTDIR */")
    open(ARM, "w", encoding="utf-8").write(s)
print("arm ok")

k = open(KE, "r", encoding="utf-8").read()
if "g0245d_vnprobe" not in k:
    old = "\t\tg0245d_sysos[8 + m] = vnode_lookup(pathbuf, 0, &vp, vfs_context_current());\n"
    new = old + ("\t\t{ extern int g0245d_vnprobe[8];\n"
                 "\t\t  snprintf(pathbuf, sizeof(pathbuf), \"%s/System/Library/Caches/com.apple.dyld\", mps[m]);\n"
                 "\t\t  { vnode_t dvp2 = NULLVP;\n"
                 "\t\t    if (vnode_lookup(pathbuf, 0, &dvp2, vfs_context_current()) == 0 && dvp2 != NULLVP) {\n"
                 "\t\t      g0245d_vnprobe[0] = (int)vnode_vtype(dvp2);\n"
                 "\t\t      g0245d_vnprobe[1] = (int)(uintptr_t)dvp2;\n"
                 "\t\t      g0245d_vnprobe[6] = (int)dvp2->v_tag;\n"
                 "\t\t      vnode_put(dvp2);\n"
                 "\t\t    } } }\n")
    assert k.count(old) == 1, ("ke", k.count(old))
    k = k.replace(old, new)
    open(KE, "w", encoding="utf-8").write(k)
print("ke ok")

v = open(VS, "r", encoding="utf-8").read()
if "g0245d_vnprobe" not in v:
    old2 = "\t\t\tif (vnode_vtype(dvp_at) != VDIR) {\n\t\t\t\tvnode_put(dvp_at);\n\t\t\t\treturn ENOTDIR;\n\t\t\t}"
    new2 = ("\t\t\t{ extern int g0245d_vnprobe[8];\n"
            "\t\t\t  g0245d_vnprobe[2] = (int)vnode_vtype(dvp_at);\n"
            "\t\t\t  g0245d_vnprobe[3] = (int)(uintptr_t)dvp_at;\n"
            "\t\t\t  g0245d_vnprobe[4] = (int)dvp_at->v_tag;\n"
            "\t\t\t  g0245d_vnprobe[5]++; }\n"
            + old2)
    assert v.count(old2) >= 1, ("vs", v.count(old2))
    v = v.replace(old2, new2, 1)
    open(VS, "w", encoding="utf-8").write(v)
print("vs ok")
print("PATCH1160 DONE")
