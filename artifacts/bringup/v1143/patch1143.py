# -*- coding: utf-8 -*-
# v1143: v1142 proved launchd blocks in AppleImage4's sysctl handler
# (img4.ignition_blob) on a mutex gate held by another thread. Capture the
# HOLDER thread's fields at gate_wait entry (holder is alive by definition):
# task ptr, state, sched_pri, wait_result, wait_event, continuation, user PC.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
LK  = T + "/osfmk/kern/locks.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

# ---- globals ---------------------------------------------------------------
a = rd(ARM)
if "g0245d_nth_hold_ok" not in a:
    old = "unsigned long long g0245d_nth_ret1, g0245d_nth_fp1;\n"
    new = old + (
        "/* g0245d v1143: gate holder thread captured at block time. */\n"
        "unsigned long long g0245d_nth_hold64, g0245d_nth_hold_task64;\n"
        "unsigned long long g0245d_nth_hold_wev64, g0245d_nth_hold_cont64,\n"
        "    g0245d_nth_hold_upc64;\n"
        "unsigned int g0245d_nth_hold_state, g0245d_nth_hold_pri,\n"
        "    g0245d_nth_hold_wres, g0245d_nth_hold_ok;\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm globals ok")

# ---- locks.c holder capture -------------------------------------------------
s = rd(LK)
BAD = ("\t\t    extern struct arm_saved_state *find_user_regs(void *);\n"
       "\t\t    extern unsigned long long ml_get_backtrace_pc(void *);\n")
if "g0245d v1143" in s and BAD in s:
    s = s.replace(BAD, "")
    print("removed conflicting externs from existing probe")
    wr(LK, s)
if "g0245d v1143" not in s:
    old = ("\t\t  g0245d_nth_ret1 =\n"
           "\t\t      (unsigned long long)(unsigned long)__builtin_return_address(1);\n")
    assert s.count(old) == 1, "ret1 anchor=%d" % s.count(old)
    new = old + (
        "\t\t  { /* g0245d v1143: holder thread of this gate */\n"
        "\t\t    extern unsigned long long g0245d_nth_hold64,\n"
        "\t\t        g0245d_nth_hold_task64, g0245d_nth_hold_wev64,\n"
        "\t\t        g0245d_nth_hold_cont64, g0245d_nth_hold_upc64;\n"
        "\t\t    extern unsigned int g0245d_nth_hold_state,\n"
        "\t\t        g0245d_nth_hold_pri, g0245d_nth_hold_wres,\n"
        "\t\t        g0245d_nth_hold_ok;\n"
        "\t\t    struct arm_saved_state *_gssh;\n"
        "\t\t    unsigned long long _sd = gate->gt_data;\n"
        "\t\t    thread_t _hh = (thread_t)(unsigned long)(_sd & ~0x3ULL);\n"
        "\t\t    g0245d_nth_hold64 = _sd;\n"
        "\t\t    if ((_sd >> 40ULL) == 0xffffffULL) {\n"
        "\t\t      g0245d_nth_hold_state = (unsigned int)_hh->state;\n"
        "\t\t      g0245d_nth_hold_pri =\n"
        "\t\t          (unsigned int)(unsigned short)_hh->sched_pri;\n"
        "\t\t      g0245d_nth_hold_wres = (unsigned int)_hh->wait_result;\n"
        "\t\t      g0245d_nth_hold_wev64 =\n"
        "\t\t          (unsigned long long)_hh->wait_event;\n"
        "\t\t      g0245d_nth_hold_cont64 = (unsigned long long)\n"
        "\t\t          (unsigned long)(void *)_hh->continuation;\n"
        "\t\t      g0245d_nth_hold_task64 = (unsigned long long)\n"
        "\t\t          (unsigned long)(void *)get_threadtask(_hh);\n"
        "\t\t      _gssh = find_user_regs(_hh);\n"
        "\t\t      g0245d_nth_hold_upc64 =\n"
        "\t\t          (_gssh != NULL) ? ml_get_backtrace_pc(_gssh) : 0ULL;\n"
        "\t\t      g0245d_nth_hold_ok = 1u;\n"
        "\t\t    } }\n")
    s = s.replace(old, new)
    print("locks.c holder probe added")
    wr(LK, s)

print("PATCH1143 DONE")
