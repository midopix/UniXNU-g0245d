ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
PM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/pmap/pmap.c"
a = open(ARM).read()
if "g0245d_pei" in a:
    print("skip")
else:
    B = "unsigned int g0245d_dy_n;                /* v1192 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + "unsigned long long g0245d_pei[64][8];    /* v1193 pmap_enter ring (dyld DATA pages) */\nunsigned int g0245d_pei_n;               /* v1193 */\n", 1)
    open(ARM, "w").write(a)

    s = open(PM).read()
    A = ("\tvalidate_pmap_mutable(pmap);\n\n"
         "#if XNU_MONITOR\n"
         "\tif (__improbable((options & PMAP_OPTIONS_NOWAIT) == 0)) {\n"
         "\t\tpanic(\"pmap_enter_options() called without PMAP_OPTIONS_NOWAIT set\");\n"
         "\t}\n"
         "#endif\n")
    assert s.count(A) == 1, s.count(A)
    HOOK = ("\n\t{ extern unsigned long long g0245d_dy[4][2]; extern unsigned int g0245d_dy_n, g0245d_pei_n;\n"
            "\t  extern unsigned long long g0245d_pei[64][8];\n"
            "\t  if (pmap != kernel_pmap && g0245d_pei_n < 64u && g0245d_dy_n > 0u) {\n"
            "\t    unsigned int _di; unsigned long long _off = 0; int _hit = 0;\n"
            "\t    for (_di = 0; _di < 4u && _di < g0245d_dy_n; _di++) {\n"
            "\t      if ((unsigned long long)v >= g0245d_dy[_di][0] && (unsigned long long)v < g0245d_dy[_di][1]) {\n"
            "\t        _off = (unsigned long long)v - g0245d_dy[_di][0]; _hit = 1;\n"
            "\t      }\n"
            "\t    }\n"
            "\t    if (_hit && _off >= 0x88000ull) {\n"
            "\t      unsigned int _pi = g0245d_pei_n++;\n"
            "\t      g0245d_pei[_pi][0] = (unsigned long long)v;\n"
            "\t      g0245d_pei[_pi][1] = (unsigned long long)pa;\n"
            "\t      g0245d_pei[_pi][2] = (unsigned long long)(unsigned int)prot | ((unsigned long long)(unsigned int)fault_type << 32);\n"
            "\t      g0245d_pei[_pi][3] = (unsigned long long)__builtin_return_address(0);\n"
            "\t      g0245d_pei[_pi][4] = (unsigned long long)__builtin_return_address(1);\n"
            "\t      g0245d_pei[_pi][5] = (unsigned long long)__builtin_return_address(2);\n"
            "\t      g0245d_pei[_pi][6] = (unsigned long long)flags;\n"
            "\t      g0245d_pei[_pi][7] = (unsigned long long)options;\n"
            "\t    } } }\n")
    s = s.replace(A, A + HOOK, 1)
    open(PM, "w").write(s)
    print("v1193 patched")
