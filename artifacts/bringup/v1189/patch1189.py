ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
s = open(ARM).read()
if "g0245d_d0" in s:
    print("skip")
else:
    A = "unsigned int g0245d_pmx_n;"
    # find def occurrence (the one with comment /* v1188 */)
    idx = s.find("unsigned int g0245d_pmx_n;             /* v1188 */")
    assert idx > 0
    s = s[:idx] + "unsigned long long g0245d_d0[16], g0245d_d1[8];   /* v1189 page reads */\n" + s[idx:]
    B = "\t\textern unsigned int g0245d_pmx_n;\n"
    assert s.count(B) == 1, s.count(B)
    s = s.replace(B, B + "\t\textern unsigned long long g0245d_d0[16], g0245d_d1[8];\n", 1)
    C = "\t\t\t\t(void)(copyin)((user_addr_t)(b + 0x88008ull), (void *)(&g0245d_pmx[13]), 8);\n"
    assert s.count(C) == 1, s.count(C)
    s = s.replace(C, C +
        "\t\t\t\t(void)(copyin)((user_addr_t)(b + 0x88000ull), (void *)(&g0245d_d0[0]), 128);\n"
        "\t\t\t\t(void)(copyin)((user_addr_t)(b + 0x88178ull), (void *)(&g0245d_d1[0]), 64);\n", 1)
    open(ARM, "w").write(s)
    print("v1189 patched")
