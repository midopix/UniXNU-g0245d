# -*- coding: utf-8 -*-
# v1145: the AppleImage4 gate's gt_data holds a vm_pageout pointer, but the
# gate-op ring shows NO close on it. Decide between "stale recycled memory"
# and "raw write": (a) enlarge the gate-op ring to 64 and add op7=gate_init
# (records gt_data BEFORE bzero -> tells if the gate was really allocated/
# initialised, by whom and with what old content); (b) op6=lck_mtx_gate_wait
# entry for ALL threads (+lock ptr in arg); (c) dump 16 words around the
# gate + the lock word at launchd's block.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- globals ---------------------------------------------------------------
a = rd(ARM)
if "g0245d_ga_arg" not in a:
    old1 = "unsigned long long g0245d_ga_gate[24], g0245d_ga_thr[24];\n"
    new1 = "unsigned long long g0245d_ga_gate[64], g0245d_ga_thr[64];\n"
    assert a.count(old1) == 1, "glob1=%d" % a.count(old1)
    a = a.replace(old1, new1)
    old2 = "unsigned int g0245d_ga_lr[24], g0245d_ga_tick[24], g0245d_ga_op[24];\n"
    new2 = "unsigned int g0245d_ga_lr[64], g0245d_ga_tick[64], g0245d_ga_op[64];\n"
    assert a.count(old2) == 1, "glob2=%d" % a.count(old2)
    a = a.replace(old2, new2)
    old3 = "unsigned int g0245d_ga_i, g0245d_ga_n;\n"
    new3 = old3 + (
        "/* g0245d v1145: per-slot arg (op7: gt_data before init; op6: lock ptr),\n"
        "   plus launchd's lock ptr/word and the 16 words around its gate. */\n"
        "unsigned long long g0245d_ga_arg[64];\n"
        "unsigned long long g0245d_nth_lock64, g0245d_nth_around[16];\n"
        "unsigned int g0245d_nth_lockw0;\n")
    assert a.count(old3) == 1, "glob3=%d" % a.count(old3)
    a = a.replace(old3, new3)
    wr(ARM, a); print("arm globals ok")

# ---- locks.c ---------------------------------------------------------------
s = rd(LK)
# (a) ring 24 -> 64 in the five v1144 probes
n = s.count("g0245d_ga_i & 23u")
assert n == 5, "mask count=%d" % n
s = s.replace("g0245d_ga_i & 23u", "g0245d_ga_i & 63u")
for _nm in ("g0245d_ga_gate[24]", "g0245d_ga_thr[24]", "g0245d_ga_lr[24]",
            "g0245d_ga_tick[24]", "g0245d_ga_op[24]"):
    c = s.count(_nm)
    assert c == 5, "%s count=%d" % (_nm, c)
    s = s.replace(_nm, _nm.replace("[24]", "[64]"))

RINGDECL = ("\t  extern unsigned long long g0245d_ga_gate[64], g0245d_ga_thr[64],\n"
            "\t      g0245d_ga_arg[64];\n"
            "\t  extern unsigned int g0245d_ga_lr[64], g0245d_ga_tick[64],\n"
            "\t      g0245d_ga_op[64];\n"
            "\t  extern unsigned int g0245d_ga_i, g0245d_ga_n, g0245d_tick_raw;\n"
            "\t  unsigned int _gi = g0245d_ga_i & 63u;\n"
            "\t  g0245d_ga_gate[_gi] =\n"
            "\t      (unsigned long long)(unsigned long)(void *)gate;\n"
            "\t  g0245d_ga_thr[_gi] =\n"
            "\t      (unsigned long long)(unsigned long)(void *)current_thread();\n"
            "\t  g0245d_ga_lr[_gi] = (unsigned int)((unsigned long)\n"
            "\t      __builtin_return_address(0) & 0xffffffffUL);\n"
            "\t  g0245d_ga_tick[_gi] = g0245d_tick_raw;\n")

# (b) gate_init probe (op 7)
if "g0245d v1145: gate_init" not in s:
    anc = ("gate_init(gate_t *gate, uint type)\n{\n"
           "\tbzero(gate, sizeof(gate_t));\n")
    assert s.count(anc) == 1, "gate_init anc=%d" % s.count(anc)
    probe = ("\n\t{ /* g0245d v1145: gate_init ring (pre-init content) */\n"
             + RINGDECL +
             "\t  g0245d_ga_op[_gi] = 7u;\n"
             "\t  g0245d_ga_arg[_gi] = (unsigned long long)gate->gt_data;\n"
             "\t  g0245d_ga_i++;\n"
             "\t  ++g0245d_ga_n;\n"
             "\t}\n")
    s = s.replace(anc, anc.replace("\tbzero(gate, sizeof(gate_t));\n", "") + probe + "\tbzero(gate, sizeof(gate_t));\n")
    print("gate_init probed")

# (c) lck_mtx_gate_wait entry probe (op 6, all threads) + launchd lock capture
if "g0245d v1145: lck_mtx_gate_wait" not in s:
    anc = ("lck_mtx_gate_wait(lck_mtx_t *lock, gate_t *gate, lck_sleep_action_t lck_sleep_action, wait_interrupt_t interruptible, uint64_t deadline)\n{\n")
    assert s.count(anc) == 1, "gw anc=%d" % s.count(anc)
    probe = ("\t{ /* g0245d v1145: lck_mtx_gate_wait entry ring + launchd lock */\n"
             + RINGDECL +
             "\t  g0245d_ga_op[_gi] = 6u;\n"
             "\t  g0245d_ga_arg[_gi] = (unsigned long long)(unsigned long)(void *)lock;\n"
             "\t  g0245d_ga_i++;\n"
             "\t  ++g0245d_ga_n;\n"
             "\t  { extern unsigned long long g0245d_p1_nthr64;\n"
             "\t    extern unsigned long long g0245d_nth_lock64;\n"
             "\t    extern unsigned int g0245d_nth_lockw0;\n"
             "\t    if (g0245d_p1_nthr64 != 0ULL &&\n"
             "\t        (unsigned long long)(unsigned long)(void *)current_thread() ==\n"
             "\t        g0245d_p1_nthr64) {\n"
             "\t\t    g0245d_nth_lock64 =\n"
             "\t\t        (unsigned long long)(unsigned long)(void *)lock;\n"
             "\t\t    g0245d_nth_lockw0 = ((unsigned int *)(void *)lock)[0];\n"
             "\t    } }\n"
             "\t}\n")
    s = s.replace(anc, anc + probe)
    print("lck_mtx_gate_wait probed")

# (d) 16 words around the gate at launchd's gate_facts capture
if "g0245d_nth_around" not in s:
    old = "\t\t  g0245d_nth_gate_w[2] = gate->gt_flags;\n"
    assert s.count(old) == 1, "gw2 anc=%d" % s.count(old)
    new = old + (
        "\t\t  { extern unsigned long long g0245d_nth_around[16];\n"
        "\t\t    int _ai;\n"
        "\t\t    for (_ai = -8; _ai < 8; _ai++)\n"
        "\t\t      g0245d_nth_around[_ai + 8] =\n"
        "\t\t          ((unsigned long long *)(void *)gate)[_ai];\n"
        "\t\t  }\n")
    s = s.replace(old, new)
    print("around dump added")

wr(LK, s)
print("PATCH1145 DONE")
