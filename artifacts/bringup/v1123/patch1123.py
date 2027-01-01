# -*- coding: utf-8 -*-
# v1123: v1122 facts - pmap/map limits all sane (map [0x100ada000,0x2a0000000),
# pmap max 256GB, pmap_expand 2109 calls 0 out-of-range), and the LAST
# bcopyout stack fault's vm_fault returned KERN_SUCCESS. Yet exec still died at
# "unexpected SIGKILL of launchd" (psignal_internal, panic_plain).
# Probes (no control-flow change):
#   * psignal_internal: was signal_reason NULL? namespace/code if not
#   * kern_exec badtoolate: `error` value + exec_failure_reason code
#   * exec_copyout_strings return value, exec_add_apple_strings return value
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SIG = T + "/bsd/kern/kern_sig.c"
EXE = T + "/bsd/kern/kern_exec.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_sk_code" not in a:
    old = "unsigned int  g0245d_pm_n, g0245d_pm_minl, g0245d_pm_minh,\n              g0245d_pm_maxl, g0245d_pm_maxh;\n"
    assert a.count(old) == 1, a.count(old)
    add = ("/* g0245d v1123: exec-failure decoding */\n"
           "unsigned int  g0245d_sk_has, g0245d_sk_ns, g0245d_sk_code;\n"
           "unsigned int  g0245d_btl_n, g0245d_btl_err, g0245d_btl_ns, g0245d_btl_code;\n"
           "unsigned int  g0245d_cos_n, g0245d_cos_err, g0245d_aas_n, g0245d_aas_err;\n")
    a = a.replace(old, old + add, 1)
    wr(ARM, a); print("arm ok")

s = rd(SIG)
if "g0245d_sk_code" not in s:
    old = ("\t/* catch unexpected initproc kills early for easier debuggging */\n"
           "\tif (signum == SIGKILL && p == initproc) {\n")
    assert s.count(old) == 1, s.count(old)
    add = ("\t{ extern unsigned int g0245d_sk_has, g0245d_sk_ns, g0245d_sk_code;\n"
           "\t  g0245d_sk_has = (signal_reason != NULL) ? 1u : 0u;\n"
           "\t  g0245d_sk_ns = 0xffffffffu; g0245d_sk_code = 0xffffffffu;\n"
           "\t  if (signal_reason != NULL) {\n"
           "\t\tg0245d_sk_ns = (unsigned int)signal_reason->osr_namespace;\n"
           "\t\tg0245d_sk_code = (unsigned int)signal_reason->osr_code;\n"
           "\t  } }\n")
    s = s.replace(old, old + add, 1)
    wr(SIG, s); print("sig ok")

e = rd(EXE)
if "g0245d_btl_code" not in e:
    old = ("badtoolate:\n"
           "\t/* Don't allow child process to execute any instructions */\n"
           "\tif (!spawn) {\n")
    assert e.count(old) == 1, e.count(old)
    add = ("\t{ extern unsigned int g0245d_btl_n, g0245d_btl_err, g0245d_btl_ns,\n"
           "\t      g0245d_btl_code;\n"
           "\t  g0245d_btl_n++;\n"
           "\t  g0245d_btl_err = (unsigned int)(error & 0xffff);\n"
           "\t  g0245d_btl_ns = 0xffffffffu; g0245d_btl_code = 0xffffffffu;\n"
           "\t  if (exec_failure_reason != OS_REASON_NULL) {\n"
           "\t\tg0245d_btl_ns = (unsigned int)exec_failure_reason->osr_namespace;\n"
           "\t\tg0245d_btl_code = (unsigned int)exec_failure_reason->osr_code;\n"
           "\t  } }\n")
    e = e.replace(old, old + add, 1)
    print("exec btl ok")

if "g0245d_cos_err" not in e:
    old = "\t\terror = exec_copyout_strings(imgp, &ap);\n"
    assert e.count(old) == 1, e.count(old)
    add = ("\t\t{ extern unsigned int g0245d_cos_n, g0245d_cos_err;\n"
           "\t\t  g0245d_cos_n++; g0245d_cos_err = (unsigned int)(error & 0xffff); }\n")
    e = e.replace(old, old + add, 1)
    print("exec cos ok")

if "g0245d_aas_err" not in e:
    old = "\terror = exec_add_apple_strings(imgp, &load_result); /* copies out main thread port */\n"
    assert e.count(old) == 1, e.count(old)
    add = ("\t{ extern unsigned int g0245d_aas_n, g0245d_aas_err;\n"
           "\t  g0245d_aas_n++; g0245d_aas_err = (unsigned int)(error & 0xffff); }\n")
    e = e.replace(old, old + add, 1)
    print("exec aas ok")
wr(EXE, e)
print("PATCH1123 DONE")
