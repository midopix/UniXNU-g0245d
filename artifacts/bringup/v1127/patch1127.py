# -*- coding: utf-8 -*-
# v1127: kext ghosts include PLATFORM-CRITICAL drivers (DT IOPanicPlatform
# panics without them), so keep them alive as in v1125 and instead neutralize
# the MAC layer exactly at the exec decision point:
#  1) revert the lsef zeroing (keep capture probe)
#  2) at mac_cred_check_label_update_execve entry: capture+print the ghost
#     policy names, then purge the policy list (this runs before the label
#     update pass, so the exec sees zero policies from here on)
#  3) belt: force error=0 before *labelupdateerror in mac_cred_label_update_execve
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
MB  = T + "/security/mac_base.c"
MV  = T + "/security/mac_vfs.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_pl_n" not in a:
    old = "unsigned int  g0245d_pb_name[9];\n"
    assert a.count(old) == 1, "arm anchor"
    add = ("/* g0245d v1127: exec-time policy purge + ghost names */\n"
           "unsigned int  g0245d_pl_n, g0245d_pl_nload, g0245d_pl_smax, g0245d_pl_e0, g0245d_pl_e1, g0245d_pl_e2, g0245d_pl_after;\n"
           "unsigned int  g0245d_pl_name[9];\n")
    a = a.replace(old, old + add, 1); wr(ARM, a); print("arm ok")

b = rd(MB)
old = ("\t{ extern unsigned int g0245d_lsef;\n"
       "\t  g0245d_lsef = (unsigned int)(unsigned long)(void *)load_security_extensions_function;\n"
       "\t  load_security_extensions_function = 0; }\n")
assert b.count(old) == 1, "lsef anchor: %d" % b.count(old)
new = ("\t{ extern unsigned int g0245d_lsef;\n"
       "\t  g0245d_lsef = (unsigned int)(unsigned long)(void *)load_security_extensions_function; }\n")
b = b.replace(old, new, 1); wr(MB, b); print("mb ok (lsef restored)")

v = rd(MV)
if "g0245d_pl_n" not in v:
    old = ("int\nmac_cred_check_label_update_execve(vfs_context_t ctx, struct vnode *vp, off_t offset,\n"
           "    struct vnode *scriptvp, struct label *scriptvnodelabel, struct label *execlabel,\n"
           "    struct proc *p, void *macextensions)\n{\n")
    assert v.count(old) == 1, "check anchor: %d" % v.count(old)
    add = ("int\nmac_cred_check_label_update_execve(vfs_context_t ctx, struct vnode *vp, off_t offset,\n"
           "    struct vnode *scriptvp, struct label *scriptvnodelabel, struct label *execlabel,\n"
           "    struct proc *p, void *macextensions)\n{\n"
           "\t{ extern unsigned int g0245d_pl_n, g0245d_pl_nload, g0245d_pl_smax,\n"
           "\t    g0245d_pl_e0, g0245d_pl_e1, g0245d_pl_e2, g0245d_pl_after;\n"
           "\t  extern unsigned int g0245d_pl_name[9];\n"
           "\t  u_int _gi; int _k;\n"
           "\t  g0245d_pl_n++;\n"
           "\t  g0245d_pl_nload = mac_policy_list.numloaded;\n"
           "\t  g0245d_pl_smax = mac_policy_list.staticmax;\n"
           "\t  if (mac_policy_list.entries != NULL) {\n"
           "\t\tg0245d_pl_e0 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[0].mpc;\n"
           "\t\tg0245d_pl_e1 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[1].mpc;\n"
           "\t\tg0245d_pl_e2 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[2].mpc;\n"
           "\t\tfor (_gi = 0; _gi < 8; _gi++) {\n"
           "\t\t\tif (mac_policy_list.entries[_gi].mpc == NULL || _gi >= 3) { continue; }\n"
           "\t\t\tconst char *_nm = mac_policy_list.entries[_gi].mpc->mpc_name;\n"
           "\t\t\tif (_nm == NULL) { continue; }\n"
           "\t\t\tfor (_k = 0; _k < 11; _k++) {\n"
           "\t\t\t\t((char *)g0245d_pl_name)[_gi * 12 + _k] = _nm[_k];\n"
           "\t\t\t\tif (_nm[_k] == 0) { break; }\n"
           "\t\t\t}\n"
           "\t\t}\n"
           "\t\tfor (_gi = 0; _gi < 8; _gi++) {\n"
           "\t\t\tmac_policy_list.entries[_gi].mpc = NULL;\n"
           "\t\t}\n"
           "\t  }\n"
           "\t  mac_policy_list.numloaded = 0;\n"
           "\t  mac_policy_list.maxindex = 0;\n"
           "\t  mac_policy_list.staticmax = 0;\n"
           "\t  mac_policy_list.freehint = 0;\n"
           "\t  g0245d_pl_after = mac_policy_list.numloaded;\n"
           "\t}\n")
    v = v.replace(old, add, 1)
    old = ("\t{ extern unsigned int g0245d_mv_err;\n"
           "\t  g0245d_mv_err = (unsigned int)error; }\n"
           "\t*labelupdateerror = error;\n")
    assert v.count(old) == 1, "err anchor: %d" % v.count(old)
    new = ("\t{ extern unsigned int g0245d_mv_err;\n"
           "\t  g0245d_mv_err = (unsigned int)error; }\n"
           "\terror = 0; /* g0245d v1127: this board runs no exec MAC policies */\n"
           "\t*labelupdateerror = error;\n")
    v = v.replace(old, new, 1)
    wr(MV, v); print("mv ok")

print("PATCH1127 DONE")
