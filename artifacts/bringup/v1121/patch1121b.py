# -*- coding: utf-8 -*-
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
SLEH = T + "/osfmk/arm64/sleh.c"
KTC = T + "/bsd/kern/kern_trustcache.c"

s = open(SLEH, "r", encoding="utf-8").read()
k = open(KTC, "r", encoding="utf-8").read()

CAP = (
    "\t{ extern void *amfi;\n"
    "\t  extern unsigned int g0245d_pw_n, g0245d_pw_msg, g0245d_pw_pc, g0245d_pw_lr,\n"
    "\t      g0245d_pw_esr, g0245d_pw_far, g0245d_pw_cpsr, g0245d_pw_x0, g0245d_pw_x1,\n"
    "\t      g0245d_amfi_v, g0245d_amfi_tc, g0245d_amfi_q;\n"
    "\t  g0245d_pw_n++;\n"
    "\t  g0245d_pw_msg = (unsigned int)((unsigned long)msg & 0xffffffffUL);\n"
    "\t  if (ss != NULL && is_saved_state64(ss)) {\n"
    "\t\tarm_saved_state64_t *g0245d_st = saved_state64(ss);\n"
    "\t\tg0245d_pw_pc = (unsigned int)(g0245d_st->pc & 0xffffffffUL);\n"
    "\t\tg0245d_pw_lr = (unsigned int)(g0245d_st->lr & 0xffffffffUL);\n"
    "\t\tg0245d_pw_esr = g0245d_st->esr;\n"
    "\t\tg0245d_pw_far = (unsigned int)(g0245d_st->far & 0xffffffffUL);\n"
    "\t\tg0245d_pw_cpsr = g0245d_st->cpsr;\n"
    "\t\tg0245d_pw_x0 = (unsigned int)(g0245d_st->x[0] & 0xffffffffUL);\n"
    "\t\tg0245d_pw_x1 = (unsigned int)(g0245d_st->x[1] & 0xffffffffUL);\n"
    "\t  }\n"
    "\t  g0245d_amfi_v = (unsigned int)((unsigned long)amfi & 0xffffffffUL);\n"
    "\t  if (amfi != NULL) {\n"
    "\t\tunsigned long *g0245d_atab = (unsigned long *)amfi;\n"
    "\t\tg0245d_amfi_tc = (unsigned int)g0245d_atab[0x110 / 8];\n"
    "\t\tg0245d_amfi_q = (unsigned int)g0245d_atab[0x130 / 8];\n"
    "\t  } }\n"
)

if "g0245d_pw_n++;" in s:
    print("sleh already patched")
else:
    old = ("void\n"
           "panic_with_thread_kernel_state(const char *msg, arm_saved_state_t *ss)\n"
           "{\n"
           "\tboolean_t ss_valid;\n"
           "\n"
           "\tss_valid = is_saved_state64(ss);\n"
           "\tarm_saved_state64_t *state = saved_state64(ss);\n")
    assert s.count(old) == 1, "sleh anchor=%d" % s.count(old)
    s = s.replace(old, old + CAP, 1)
    open(SLEH, "w", encoding="utf-8").write(s)
    print("sleh patched")

if "g0245d_tc_bypass" in k:
    print("ktc already patched")
else:
    old = ("\tif (cdhash == NULL) {\n"
           "\t\tprintf(\"unable to query trust caches: no cdhash provided\\n\");\n"
           "\t\treturn KERN_INVALID_ARGUMENT;\n"
           "\t}\n")
    assert k.count(old) == 1, "qtc anchor=%d" % k.count(old)
    add = ("\t{ extern _Bool trust_cache_static_loaded;\n"
           "\t  extern unsigned int g0245d_tc_bypass;\n"
           "\t  if (!trust_cache_static_loaded) {\n"
           "\t\tg0245d_tc_bypass++;\n"
           "\t\treturn KERN_NOT_FOUND;   /* g0245d v1121: no trust caches on this bring-up */\n"
           "\t  } }\n")
    k = k.replace(old, old + add, 1)
    open(KTC, "w", encoding="utf-8").write(k)
    print("ktc patched")

print("PATCH1121 DONE")
