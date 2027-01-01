# -*- coding: utf-8 -*-
# v1172: deep sampler snapshots: 16-deep PCs ring + x0..x7 + sp/lr + same_pc counter
# Lets us see whether PID1 is frozen (all regs constant) or looping (regs evolve).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_run_pc16" in a:
    print("ARM already patched (v1172), skip")
else:
    old = "int g0245d_p1die[8];\n"
    assert a.count(old) == 1, ("arm defs", a.count(old))
    a = a.replace(old, old +
        "unsigned long long g0245d_run_pc16[16];\n"
        "unsigned long long g0245d_run_x4_8[4][8];\n"
        "unsigned long long g0245d_run_sp4[4], g0245d_run_lr4[4];\n"
        "unsigned int g0245d_run_pcnt, g0245d_run_same_n;\n")
    old2 = ("\t\t          g0245d_run_ux04[_ri2] =\n"
            "\t\t              (unsigned int)get_saved_state_reg(_uss, 0);\n")
    assert a.count(old2) == 1, ("arm samp", a.count(old2))
    a = a.replace(old2, old2 +
        "\t\t          { extern unsigned long long g0245d_run_pc16[16];\n"
        "\t\t            extern unsigned long long g0245d_run_x4_8[4][8];\n"
        "\t\t            extern unsigned long long g0245d_run_sp4[4], g0245d_run_lr4[4];\n"
        "\t\t            extern unsigned int g0245d_run_pcnt, g0245d_run_same_n;\n"
        "\t\t            unsigned long long _pc = (unsigned long long)get_saved_state_pc(_uss);\n"
        "\t\t            unsigned int _i3;\n"
        "\t\t            g0245d_run_pc16[g0245d_run_pcnt & 15u] = _pc;\n"
        "\t\t            if (g0245d_run_pcnt > 0u &&\n"
        "\t\t                _pc == g0245d_run_pc16[(g0245d_run_pcnt - 1u) & 15u]) {\n"
        "\t\t                g0245d_run_same_n++;\n"
        "\t\t            }\n"
        "\t\t            g0245d_run_pcnt++;\n"
        "\t\t            for (_i3 = 0u; _i3 < 8u; _i3++) {\n"
        "\t\t                g0245d_run_x4_8[_ri2][_i3] =\n"
        "\t\t                    (unsigned long long)get_saved_state_reg(_uss, _i3);\n"
        "\t\t            }\n"
        "\t\t            g0245d_run_sp4[_ri2] = (unsigned long long)get_saved_state_sp(_uss);\n"
        "\t\t            g0245d_run_lr4[_ri2] = (unsigned long long)get_saved_state_lr(_uss); }\n")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: applied v1172 deep snapshot sampler")
print("PATCH1172 DONE")
