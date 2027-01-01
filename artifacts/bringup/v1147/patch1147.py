# -*- coding: utf-8 -*-
# v1147: keep the expanded panic message (v329_msg) + panic_caller in window
# globals, so the next dump names the panic that killed the v1146 boot right
# after launchd got past the AppleImage4 gate.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
DBG = T + "/osfmk/kern/debug.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)

a = rd(ARM)
if "g0245d_pmsg" not in a:
    anchor = "unsigned long long g0245d_gw_rescue_g, g0245d_gw_rescue_h;\n"
    assert a.count(anchor) == 1, "arm anchor=%d" % a.count(anchor)
    a = a.replace(anchor, anchor +
        "/* g0245d v1147: expanded panic message + caller. */\n"
        "char g0245d_pmsg[160];\n"
        "unsigned long long g0245d_pcaller64;\n"
        "unsigned int g0245d_pmsg_ok;\n")
    wr(ARM, a); print("arm ok")

s = rd(DBG)
if "g0245d v1147" not in s:
    anc = "\t\tva_end(v329_copy);\n"
    assert s.count(anc) == 1, "dbg anchor=%d" % s.count(anc)
    blk = anc + (
        "\t\t{ /* g0245d v1147: keep expanded panic msg + caller */\n"
        "\t\t  extern char g0245d_pmsg[160];\n"
        "\t\t  extern unsigned long long g0245d_pcaller64;\n"
        "\t\t  extern unsigned int g0245d_pmsg_ok;\n"
        "\t\t  int _pi;\n"
        "\t\t  for (_pi = 0; _pi < 159; _pi++) {\n"
        "\t\t\t  g0245d_pmsg[_pi] = v329_msg[_pi];\n"
        "\t\t\t  if (v329_msg[_pi] == 0) break;\n"
        "\t\t  }\n"
        "\t\t  g0245d_pmsg[159] = 0;\n"
        "\t\t  g0245d_pcaller64 = (unsigned long long)panic_caller;\n"
        "\t\t  g0245d_pmsg_ok = 1u;\n"
        "\t\t}\n")
    s = s.replace(anc, blk)
    wr(DBG, s); print("dbg ok")
print("PATCH1147 DONE")
