# -*- coding: utf-8 -*-
# v1125: launchd SIGKILL root cause = imgp->ip_mac_return==EPERM from
# mpo_cred_label_update_execve aggregate.  Tree registers NO mac policy on
# arm64, so the policy list must be ghost data: mac_policy_list itself lives
# in SECURITY_READ_ONLY_LATE (same un-zeroed section as the garbage `amfi`
# pointer), likely holding stale stock-kernelcache policy entries.
# Fix: move mac_policy_list + mac_policy_static_entries out of __security_const_late
#      (plain globals -> properly zeroed by loader).
# Probes: as-found values at mac_policy_init entry; live values at exec
#         (mac_cred_label_update_execve) incl. ghost mpc/hook; mac_transition.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
MB  = T + "/security/mac_base.c"
MV  = T + "/security/mac_vfs.c"
EX  = T + "/bsd/kern/kern_exec.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_mp_pre_smax" not in a:
    old = "unsigned int  g0245d_mtps_n, g0245d_mtps_x18, g0245d_mtps_kr, g0245d_mtps_plat, g0245d_mtps_sdk;\n"
    assert a.count(old) == 1, "arm anchor"
    add = ("/* g0245d v1125: mac policy ghost decode */\n"
           "unsigned int  g0245d_mp_pre_smax, g0245d_mp_pre_midx, g0245d_mp_pre_nload, g0245d_mp_pre_ent, g0245d_mp_pre_e0;\n"
           "unsigned int  g0245d_mv_smax, g0245d_mv_midx, g0245d_mv_nload, g0245d_mv_ent, g0245d_mv_e0;\n"
           "unsigned int  g0245d_mv_mpc, g0245d_mv_hook, g0245d_mv_err, g0245d_mv_ghost, g0245d_mt_n, g0245d_mt;\n")
    a = a.replace(old, old + add, 1); wr(ARM, a); print("arm ok")

b = rd(MB)
if "g0245d_mp_pre_smax" not in b:
    old = ("#if !XNU_TARGET_OS_OSX\n"
           "SECURITY_READ_ONLY_LATE(mac_policy_list_t) mac_policy_list;\n"
           "SECURITY_READ_ONLY_LATE(static struct mac_policy_list_element) mac_policy_static_entries[MAC_POLICY_LIST_CHUNKSIZE];\n")
    assert b.count(old) == 1, "mb list anchor"
    new = ("#if !XNU_TARGET_OS_OSX\n"
           "/* g0245d v1125: __security_const_late is not zero-populated by our custom image;\n"
           " * stale stock-kernelcache data there made MACF walk ghost AMFI/Sandbox policies\n"
           " * which EPERM'd launchd (OS_REASON_EXEC/EXEC_EXIT_REASON_SECURITY_POLICY). */\n"
           "mac_policy_list_t mac_policy_list;\n"
           "static struct mac_policy_list_element mac_policy_static_entries[MAC_POLICY_LIST_CHUNKSIZE];\n")
    b = b.replace(old, new, 1)
    old = "mac_policy_init(void)\n{\n\tmac_policy_list.numloaded = 0;\n"
    assert b.count(old) == 1, "mb init anchor"
    add = ("mac_policy_init(void)\n{\n"
           "\t{ extern unsigned int g0245d_mp_pre_smax, g0245d_mp_pre_midx, g0245d_mp_pre_nload,\n"
           "\t  g0245d_mp_pre_ent, g0245d_mp_pre_e0;\n"
           "\t  g0245d_mp_pre_smax = mac_policy_list.staticmax;\n"
           "\t  g0245d_mp_pre_midx = mac_policy_list.maxindex;\n"
           "\t  g0245d_mp_pre_nload = mac_policy_list.numloaded;\n"
           "\t  g0245d_mp_pre_ent = (unsigned int)(unsigned long)(void *)mac_policy_list.entries;\n"
           "\t  if (mac_policy_list.entries != NULL) {\n"
           "\t\tg0245d_mp_pre_e0 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[0].mpc;\n"
           "\t  } }\n"
           "\tmac_policy_list.numloaded = 0;\n")
    b = b.replace(old, add, 1); wr(MB, b); print("mb ok")

v = rd(MV)
if "g0245d_mv_smax" not in v:
    old = "\tposix_cred_t pcred = posix_cred_get(new);\n"
    assert v.count(old) == 1, "mv pcred anchor: %d" % v.count(old)
    add = ("\t{ extern unsigned int g0245d_mv_smax, g0245d_mv_midx, g0245d_mv_nload,\n"
           "\t  g0245d_mv_ent, g0245d_mv_e0;\n"
           "\t  g0245d_mv_smax = mac_policy_list.staticmax;\n"
           "\t  g0245d_mv_midx = mac_policy_list.maxindex;\n"
           "\t  g0245d_mv_nload = mac_policy_list.numloaded;\n"
           "\t  g0245d_mv_ent = (unsigned int)(unsigned long)(void *)mac_policy_list.entries;\n"
           "\t  if (mac_policy_list.entries != NULL) {\n"
           "\t\tg0245d_mv_e0 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[0].mpc;\n"
           "\t  } }\n")
    v = v.replace(old, old + add, 1)
    old = ("\t\t\t\terror = mac_error_select(hook(cred, new, vfs_context_proc(ctx), vp, offset, scriptvp,\n"
           "\t\t\t\t    mac_vnode_label(vp), scriptvnodelabel, execl, csflags, spawnattr, spawnattrlen, disjoint),\n"
           "\t\t\t\t    error);\n")
    assert v.count(old) == 1, "mv loop anchor: %d" % v.count(old)
    add = ("\t\t\t\t{ extern unsigned int g0245d_mv_mpc, g0245d_mv_hook, g0245d_mv_ghost;\n"
           "\t\t\t\t  g0245d_mv_mpc = (unsigned int)(unsigned long)(void *)mpc;\n"
           "\t\t\t\t  g0245d_mv_hook = (unsigned int)(unsigned long)(void *)hook;\n"
           "\t\t\t\t  g0245d_mv_ghost++; }\n")
    v = v.replace(old, add + old, 1)
    old = "\t*labelupdateerror = error;\n"
    assert v.count(old) == 1, "mv err anchor"
    add = ("\t{ extern unsigned int g0245d_mv_err;\n"
           "\t  g0245d_mv_err = (unsigned int)error; }\n")
    v = v.replace(old, add + old, 1)
    wr(MV, v); print("mv ok")

e = rd(EX)
if "g0245d_mt_n" not in e:
    old = "\t\tp,\n\t\t&imgp->ip_px_smpx);\n"
    assert e.count(old) == 1, "exec smpx anchor: %d" % e.count(old)
    add = ("\t{ extern unsigned int g0245d_mt_n, g0245d_mt;\n"
           "\t  g0245d_mt_n++; g0245d_mt = (unsigned int)mac_transition; }\n")
    e = e.replace(old, old + add, 1); wr(EX, e); print("exec ok")

print("PATCH1125 DONE")
