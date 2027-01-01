# -*- coding: utf-8 -*-
# v1140: the launchd thread is in TH_WAIT on event 0xfffffff6_e0c99300 and
# never wakes. Record WHERE it went to sleep:
#  (1) assert_wait* variants only (not the wakeup_* functions, which also
#      carry the NO_EVENT check): if the calling thread is the launchd
#      thread (g0245d_p1_nthr64), record event(64) + caller LR + tick;
#  (2) thread_block_reason: record the continuation + LR + tick for the
#      launchd thread.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SP  = T + "/osfmk/kern/sched_prim.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
import re

# ---- globals (idempotent) --------------------------------------------------
a = rd(ARM)
if "g0245d_nth_wait_lr" not in a:
    old = "\nunsigned long long g0245d_ktask64;\n"
    new = old + (
        "/* g0245d v1140: where the launchd thread went to sleep. */\n"
        "unsigned long long g0245d_nth_wait_ev;\n"
        "unsigned int g0245d_nth_wait_lr, g0245d_nth_wait_tick, g0245d_nth_wait_n;\n"
        "unsigned long long g0245d_nth_blk_con;\n"
        "unsigned int g0245d_nth_blk_lr, g0245d_nth_blk_tick, g0245d_nth_blk_n;\n")
    assert a.count(old) == 1, "glob anchor=%d" % a.count(old)
    a = a.replace(old, new)
    wr(ARM, a); print("arm globals ok")
else:
    print("arm globals already present")

# ---- assert_wait* variants -------------------------------------------------
s = rd(SP)
if "g0245d v1140" not in s:
    PROBE = [
        "\t{ /* g0245d v1140: launchd thread's blocking site */",
        "\t  extern unsigned long long g0245d_p1_nthr64;",
        "\t  if (g0245d_p1_nthr64 != 0ULL &&",
        "\t      (unsigned long long)(unsigned long)(void *)current_thread() ==",
        "\t      g0245d_p1_nthr64) {",
        "\t\t  extern unsigned long long g0245d_nth_wait_ev;",
        "\t\t  extern unsigned int g0245d_nth_wait_lr, g0245d_nth_wait_tick,",
        "\t\t      g0245d_nth_wait_n;",
        "\t\t  extern unsigned int g0245d_tick_raw;",
        "\t\t  g0245d_nth_wait_ev =",
        "\t\t      (unsigned long long)(unsigned long)(void *)event;",
        "\t\t  g0245d_nth_wait_lr = (unsigned int)((unsigned long)",
        "\t\t      __builtin_return_address(0) & 0xffffffffUL);",
        "\t\t  g0245d_nth_wait_tick = g0245d_tick_raw;",
        "\t\t  g0245d_nth_wait_n++;",
        "\t  } }",
    ]
    lines = s.split("\n")
    out = []
    hits = []
    for i, ln in enumerate(lines):
        if ln == "\tif (__improbable(event == NO_EVENT)) {":
            fname = None
            for j in range(i, max(0, i - 30), -1):
                m = re.match(r"^([a-z_][a-z0-9_]*)\($", lines[j])
                if m:
                    fname = m.group(1); break
            if fname and fname.startswith("assert_wait"):
                out.extend(PROBE)
                hits.append(fname)
        out.append(ln)
    assert len(hits) == 5, "assert_wait hits=%d %r" % (len(hits), hits)
    s = "\n".join(out)
    print("assert_wait probed:", hits)

# ---- thread_block_reason continuation probe --------------------------------
if "g0245d_nth_blk_lr" not in s:
    old = "\t{ extern unsigned int g0245d_blk_n; g0245d_blk_n++; }\n"
    new = (old +
        "\t{ /* g0245d v1140: launchd thread's block continuation */\n"
        "\t  extern unsigned long long g0245d_p1_nthr64;\n"
        "\t  if (g0245d_p1_nthr64 != 0ULL &&\n"
        "\t      (unsigned long long)(unsigned long)(void *)self ==\n"
        "\t      g0245d_p1_nthr64) {\n"
        "\t\t  extern unsigned long long g0245d_nth_blk_con;\n"
        "\t\t  extern unsigned int g0245d_nth_blk_lr, g0245d_nth_blk_tick,\n"
        "\t\t      g0245d_nth_blk_n;\n"
        "\t\t  extern unsigned int g0245d_tick_raw;\n"
        "\t\t  g0245d_nth_blk_con =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)continuation;\n"
        "\t\t  g0245d_nth_blk_lr = (unsigned int)((unsigned long)\n"
        "\t\t      __builtin_return_address(0) & 0xffffffffUL);\n"
        "\t\t  g0245d_nth_blk_tick = g0245d_tick_raw;\n"
        "\t\t  g0245d_nth_blk_n++;\n"
        "\t  } }\n")
    c2 = s.count(old)
    assert c2 == 1, "blk_n anchor=%d" % c2
    s = s.replace(old, new)
    print("thread_block_reason probed")
wr(SP, s)

print("PATCH1140 DONE")
