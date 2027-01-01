# -*- coding: utf-8 -*-
# v1121 - v1120 facts: the priority bump let PID1 run: it entered
# bsdinit_task (pid1_phase=30), exec'd (exec_n=1, exec_pid=1) and then died
# inside amfi->TrustCache.query(): the `amfi` global (set only by the AMFI
# kext, absent here) holds garbage from an unzeroed read-only-late segment;
# the slot at amfi+0x130 was 0x0470cf6c -> blr jumped there -> data abort
# at FAR=0 (ESR 0x96000007), LR=query_trust_cache+0x98.
#   * FIX: query_trust_cache() returns KERN_NOT_FOUND when no static trust
#     cache was ever loaded (the shared-region caller then does its
#     root_check and init is root, so the boot proceeds).
#   * INSTRUMENT: panic_with_thread_kernel_state() now snapshots
#     msg/pc/lr/esr/far/cpsr/x0-x1 plus the amfi pointer chain so any next
#     crash is fully self-describing in the 900E window.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SLEH = T + "/osfmk/arm64/sleh.c"
KTC = T + "/bsd/kern/kern_trustcache.c"

a = open(ARM, "r", encoding="utf-8").read()
s = open(SLEH, "r", encoding="utf-8").read()
k = open(KTC, "r", encoding="utf-8").read()

# ---- 1) arm_init.c: new globals (skip if already applied) ----
old = "unsigned int  g0245d_bump_pri;     /* v1120: priority written into PID1 */\n"
if "g0245d_pw_n;" in a:
    print("arm_init.c already patched")
else:
    assert a.count(old) == 1, "bump anchor=%d" % a.count(old)
    new = old + (
    "/* g0245d v1121: panic-site capture + trust-cache bypass counter */\n"
    "unsigned int  g0245d_pw_n;         /* panic_with_thread_kernel_state() hits */\n"
    "unsigned int  g0245d_pw_msg;       /* panic msg pointer (low32) */\n"
    "unsigned int  g0245d_pw_pc;\n"
    "unsigned int  g0245d_pw_lr;\n"
    "unsigned int  g0245d_pw_esr;\n"
    "unsigned int  g0245d_pw_far;\n"
    "unsigned int  g0245d_pw_cpsr;\n"
    "unsigned int  g0245d_pw_x0;\n"
    "unsigned int  g0245d_pw_x1;\n"
    "unsigned int  g0245d_amfi_v;       /* value of `amfi` at panic */\n"
    "unsigned int  g0245d_amfi_tc;      /* dword at amfi+0x110 (TrustCache.ver?) */\n"
    "unsigned int  g0245d_amfi_q;       /* slot at amfi+0x130 that was called */\n"
    "unsigned int  g0245d_tc_bypass;    /* query_trust_cache early-outs (v1121) */\n"
    )
    a = a.replace(old, new, 1)
    open(ARM, "w", encoding="utf-8").write(a)

# ---- 2) sleh.c: capture at panic_with_thread_kernel_state ----
old = ("void\n"
       "panic_with_thread_kernel_state(const char *msg, arm_saved_state_t *ss)\n"
       "{\n"
       "\tboolean_t ss_valid;\n"
       "\n"
       "\tss_valid = is_saved_state64(ss);\n"
       "\tarm_saved_state64_t *state = saved_state64(ss);\n")
if "g0245d_pw_n++;" in s:
    print("sleh.c already patched")
else:
    assert s.count(old) == 1, "sleh anchor=%d" % s.count(old)
new = old + (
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
    "\t  } }\n")
s = s.replace(old, new, 1)
open(SLEH, "w", encoding="utf-8").write(s)

# ---- 3) kern_trustcache.c: bypass when no trust caches were loaded ----
old = ("\tif (cdhash == NULL) {\n"
       "\t\tprintf(\"unable to query trust caches: no cdhash provided\\n\");\n"
       "\t\treturn KERN_INVALID_ARGUMENT;\n"
       "\t}\n")
assert k.count(old) == 1, "qtc anchor=%d" % k.count(old)
new = old + (
    "\t{ extern _Bool trust_cache_static_loaded;\n"
    "\t  extern unsigned int g0245d_tc_bypass;\n"
    "\t  if (!trust_cache_static_loaded) {\n"
    "\t\tg0245d_tc_bypass++;\n"
    "\t\treturn KERN_NOT_FOUND;   /* g0245d v1121: no trust caches on this bring-up */\n"
    "\t  } }\n")
k = k.replace(old, new, 1)
open(KTC, "w", encoding="utf-8").write(k)

print("PATCH1121 DONE")
