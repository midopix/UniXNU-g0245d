# -*- coding: utf-8 -*-
# v1144: holder of the AppleImage4 mutex gate is vm_pageout (idle-waiting on
# vm_page_free_wanted, TH_WAIT|TH_UNINT, cont=_vm_pageout_continue).
# Record EVERY gate op (try_close/close/open/handoff/steal): gate ptr,
# current thread, LR, tick, op code -> afterwards match gate==launchd-gate
# to see who closed it and when it was (never) opened.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- globals ---------------------------------------------------------------
a = rd(ARM)
if "g0245d_ga_gate" not in a:
    old = "    g0245d_nth_hold_wres, g0245d_nth_hold_ok;\n"
    new = old + (
        "/* g0245d v1144: gate ops ring. op: 1=try_close 2=close 3=open 4=handoff 5=steal */\n"
        "unsigned long long g0245d_ga_gate[24], g0245d_ga_thr[24];\n"
        "unsigned int g0245d_ga_lr[24], g0245d_ga_tick[24], g0245d_ga_op[24];\n"
        "unsigned int g0245d_ga_i, g0245d_ga_n;\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm globals ok")

# ---- locks.c gate op rings ---------------------------------------------------
s = rd(LK)
if "g0245d v1144" not in s:
    anchors = [
        ("gate_try_close(gate_t *gate)\n{\n", 1),
        ("gate_close(gate_t* gate)\n{\n", 2),
        ("gate_open(gate_t *gate)\n{\n", 3),
        ("gate_handoff(gate_t *gate,\n    int flags)\n{\n", 4),
        ("gate_steal(gate_t *gate)\n{\n", 5),
    ]
    PROBE = ("\t{ /* g0245d v1144: gate ops ring */\n"
             "\t  extern unsigned long long g0245d_ga_gate[24], g0245d_ga_thr[24];\n"
             "\t  extern unsigned int g0245d_ga_lr[24], g0245d_ga_tick[24],\n"
             "\t      g0245d_ga_op[24];\n"
             "\t  extern unsigned int g0245d_ga_i, g0245d_ga_n, g0245d_tick_raw;\n"
             "\t  unsigned int _gi = g0245d_ga_i & 23u;\n"
             "\t  g0245d_ga_gate[_gi] =\n"
             "\t      (unsigned long long)(unsigned long)(void *)gate;\n"
             "\t  g0245d_ga_thr[_gi] =\n"
             "\t      (unsigned long long)(unsigned long)(void *)current_thread();\n"
             "\t  g0245d_ga_lr[_gi] = (unsigned int)((unsigned long)\n"
             "\t      __builtin_return_address(0) & 0xffffffffUL);\n"
             "\t  g0245d_ga_tick[_gi] = g0245d_tick_raw;\n"
             "\t  g0245d_ga_op[_gi] = %du;\n"
             "\t  g0245d_ga_i++;\n"
             "\t  ++g0245d_ga_n;\n"
             "\t}\n")
    names = []
    for anc, op in anchors:
        c = s.count(anc)
        assert c == 1, "anchor %r count=%d" % (anc[:24], c)
        s = s.replace(anc, anc + (PROBE % op))
        names.append(anc.split("(")[0])
    print("gate ops probed:", names)
    wr(LK, s)

print("PATCH1144 DONE")
