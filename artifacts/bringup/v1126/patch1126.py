# -*- coding: utf-8 -*-
# v1126: v1125 showed the 3 registered MAC policies are REAL registrations
# with mpc pointers BELOW our kernel base (0x05caee58 < 0x07023458) => ghost
# stale stock-kernelcache memory reached via kext security-extension loading
# (load_security_extensions_function / OSKext prelink stanza leftovers).
# Fix A: zero load_security_extensions_function BEFORE mac_policy_initmach()
#        would call it (board loads no kext policies at all).
# Fix B: at mac_policy_initbsd() entry, capture everything registered so far
#        (incl. first 12 bytes of each mpc_name) then purge the policy list
#        (numloaded/staticmax/maxindex=0, entries[*].mpc=NULL) and read back.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
MB  = T + "/security/mac_base.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_lsef" not in a:
    old = "unsigned int  g0245d_mv_mpc, g0245d_mv_hook, g0245d_mv_err, g0245d_mv_ghost, g0245d_mt_n, g0245d_mt;\n"
    assert a.count(old) == 1, "arm anchor"
    add = ("/* g0245d v1126: kext-policy ghost purge */\n"
           "unsigned int  g0245d_lsef;\n"
           "unsigned int  g0245d_pb_nload, g0245d_pb_smax, g0245d_pb_midx;\n"
           "unsigned int  g0245d_pb_e0, g0245d_pb_e1, g0245d_pb_e2, g0245d_pb_after;\n"
           "unsigned int  g0245d_pb_name[9];\n")
    a = a.replace(old, old + add, 1); wr(ARM, a); print("arm ok")

b = rd(MB)
if "g0245d_lsef" not in b:
    old = "mac_policy_initmach(void)\n{\n"
    assert b.count(old) == 1, "initmach anchor: %d" % b.count(old)
    add = ("mac_policy_initmach(void)\n{\n"
           "\t{ extern unsigned int g0245d_lsef;\n"
           "\t  g0245d_lsef = (unsigned int)(unsigned long)(void *)load_security_extensions_function;\n"
           "\t  load_security_extensions_function = 0; }\n")
    b = b.replace(old, add, 1)
    old = ("void\nmac_policy_initbsd(void)\n{\n"
           "\tstruct mac_policy_conf *mpc;\n"
           "\tu_int i;\n")
    assert b.count(old) == 1, "initbsd anchor: %d" % b.count(old)
    add = ("void\nmac_policy_initbsd(void)\n{\n"
           "\tstruct mac_policy_conf *mpc;\n"
           "\tu_int i;\n"
           "\t{ extern unsigned int g0245d_pb_nload, g0245d_pb_smax, g0245d_pb_midx,\n"
           "\t    g0245d_pb_e0, g0245d_pb_e1, g0245d_pb_e2, g0245d_pb_after;\n"
           "\t  extern unsigned int g0245d_pb_name[9];\n"
           "\t  u_int _gi; int _k;\n"
           "\t  g0245d_pb_nload = mac_policy_list.numloaded;\n"
           "\t  g0245d_pb_smax = mac_policy_list.staticmax;\n"
           "\t  g0245d_pb_midx = mac_policy_list.maxindex;\n"
           "\t  if (mac_policy_list.entries != NULL) {\n"
           "\t\tg0245d_pb_e0 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[0].mpc;\n"
           "\t\tg0245d_pb_e1 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[1].mpc;\n"
           "\t\tg0245d_pb_e2 = (unsigned int)(unsigned long)(void *)mac_policy_list.entries[2].mpc;\n"
           "\t\tfor (_gi = 0; _gi < 8; _gi++) {\n"
           "\t\t\tif (mac_policy_list.entries[_gi].mpc == NULL || _gi >= 3) { continue; }\n"
           "\t\t\tconst char *_nm = mac_policy_list.entries[_gi].mpc->mpc_name;\n"
           "\t\t\tif (_nm == NULL) { continue; }\n"
           "\t\t\tfor (_k = 0; _k < 11; _k++) {\n"
           "\t\t\t\t((char *)g0245d_pb_name)[_gi * 12 + _k] = _nm[_k];\n"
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
           "\t  g0245d_pb_after = mac_policy_list.numloaded;\n"
           "\t}\n")
    b = b.replace(old, add, 1); wr(MB, b); print("mb ok")

print("PATCH1126 DONE")
