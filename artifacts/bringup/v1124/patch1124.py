# -*- coding: utf-8 -*-
# v1124: v1123 facts - SIGKILL carried OS_REASON_EXEC / code 8 =
# EXEC_EXIT_REASON_SECURITY_POLICY, badtoolate never reached, copyout_strings
# and apple_strings both returned 0.  So process_signature() refused the exec:
# either imgp->ip_mac_return != 0 (kern_exec.c:8962) or
# machine_task_process_signature() failed (kern_exec.c:8893).
# Probes (no control-flow change):
#   * kern_exec.c: ip_mac_return value, ip_cs_error presence/code,
#     proc_process_signature return value + reason presence
#   * arm64/machine_task.c: x18_entitled result / platform / sdk / kr
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EXE = T + "/bsd/kern/kern_exec.c"
MT = T + "/osfmk/arm64/machine_task.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_ps_mac" not in a:
    old = "unsigned int  g0245d_cos_n, g0245d_cos_err, g0245d_aas_n, g0245d_aas_err;\n"
    assert a.count(old) == 1
    add = ("/* g0245d v1124: process_signature refusal decoding */\n"
           "unsigned int  g0245d_ps_mac_n, g0245d_ps_mac, g0245d_ps_se_n, g0245d_ps_se_c;\n"
           "unsigned int  g0245d_ps_pss_n, g0245d_ps_pss_err, g0245d_ps_pss_has, g0245d_ps_pss_c;\n"
           "unsigned int  g0245d_mtps_n, g0245d_mtps_x18, g0245d_mtps_kr, g0245d_mtps_plat, g0245d_mtps_sdk;\n")
    a = a.replace(old, old + add, 1); wr(ARM, a); print("arm ok")

e = rd(EXE)
if "g0245d_ps_mac_n" not in e:
    old = "\tif (imgp->ip_mac_return != 0) {\n"
    assert e.count(old) == 1, e.count(old)
    add = ("\t{ extern unsigned int g0245d_ps_mac_n, g0245d_ps_mac;\n"
           "\t  g0245d_ps_mac_n++; g0245d_ps_mac = (unsigned int)(imgp->ip_mac_return & 0xffffffff); }\n")
    e = e.replace(old, add + old, 1)
    old = ("\tif (imgp->ip_cs_error != OS_REASON_NULL) {\n"
           "\t\tsignature_failure_reason = imgp->ip_cs_error;\n"
           "\t\timgp->ip_cs_error = OS_REASON_NULL;\n"
           "\t\terror = EACCES;\n"
           "\t\tgoto done;\n"
           "\t}\n")
    assert e.count(old) == 1, e.count(old)
    add = ("\t{ extern unsigned int g0245d_ps_se_n, g0245d_ps_se_c;\n"
           "\t  g0245d_ps_se_n++;\n"
           "\t  g0245d_ps_se_c = 0xffffffffu;\n"
           "\t  if (imgp->ip_cs_error != OS_REASON_NULL) {\n"
           "\t\tg0245d_ps_se_c = (unsigned int)imgp->ip_cs_error->osr_code;\n"
           "\t  } }\n")
    e = e.replace(old, add + old, 1)
    old = "\t\terror = proc_process_signature(p, &signature_failure_reason);\n"
    assert e.count(old) == 1, e.count(old)
    add = ("\t\t{ extern unsigned int g0245d_ps_pss_n, g0245d_ps_pss_err,\n"
           "\t\t      g0245d_ps_pss_has, g0245d_ps_pss_c;\n"
           "\t\t  g0245d_ps_pss_n++;\n"
           "\t\t  g0245d_ps_pss_err = (unsigned int)(error & 0xffff);\n"
           "\t\t  g0245d_ps_pss_has = (signature_failure_reason != OS_REASON_NULL) ? 1u : 0u;\n"
           "\t\t  g0245d_ps_pss_c = (signature_failure_reason != OS_REASON_NULL) ?\n"
           "\t\t      (unsigned int)signature_failure_reason->osr_code : 0xffffffffu; }\n")
    e = e.replace(old, old + add, 1)
    wr(EXE, e); print("exec ok")

m = rd(MT)
if "g0245d_mtps_n" not in m:
    old = "\tbool const x18_entitled =\n"
    assert m.count(old) == 1, m.count(old)
    add2 = ("\t{ extern unsigned int g0245d_mtps_n; g0245d_mtps_n++; }\n")
    m = m.replace(old, add2 + old, 1)
    old = "\treturn kr;\n}\n"
    # this is the tail of machine_task_process_signature; check it's the right one
    idx = m.rfind(old)
    assert idx > 0
    add3 = ("\t{ extern unsigned int g0245d_mtps_x18, g0245d_mtps_kr, g0245d_mtps_plat,\n"
            "\t      g0245d_mtps_sdk;\n"
            "\t  g0245d_mtps_x18 = x18_entitled ? 1u : 0u;\n"
            "\t  g0245d_mtps_kr = (unsigned int)(kr & 0xffff);\n"
            "\t  g0245d_mtps_plat = platform; g0245d_mtps_sdk = sdk; }\n"
            "\treturn kr;\n}\n")
    m = m[:idx] + add3 + m[idx+len(old):]
    wr(MT, m); print("mt ok")

print("PATCH1124 DONE")
