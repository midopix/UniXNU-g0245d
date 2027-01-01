ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IK = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/bsddev/IOKitBSDInit.cpp"
a = open(ARM).read()
if "g0245d_ent" in a:
    print("skip")
else:
    B = "unsigned int g0245d_fsc_n;                /* v1197 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + ("char g0245d_ent[16][40];                  /* v1200 entitlement names */\n"
                          "unsigned int g0245d_ent_n;                /* v1200 */\n"), 1)
    open(ARM, "w").write(a)

    s = open(IK).read()
    OLD = ("\tif (amfi == NULL) {\n"
           "\tg0245d_tracev(\"v373 has\", (unsigned long long)(uintptr_t)__builtin_return_address(0));\n"
           "\t\treturn false;\n"
           "\t}\n")
    assert s.count(OLD) == 1, s.count(OLD)
    NEW = ("\tif (amfi == NULL) {\n"
           "\t\t/* g0245d v1200: no AMFI -> treat all entitlements as granted, log names */\n"
           "\t\t{ extern \"C\" { extern char g0245d_ent[16][40]; extern unsigned int g0245d_ent_n; }\n"
           "\t\t  if (g0245d_ent_n < 16u) { unsigned int ei = g0245d_ent_n++; int ek = 0;\n"
           "\t\t    while (ek < 39 && entitlement[ek]) { g0245d_ent[ei][ek] = entitlement[ek]; ek++; }\n"
           "\t\t    g0245d_ent[ei][ek] = 0; } }\n"
           "\t\treturn true;\n"
           "\t}\n")
    s = s.replace(OLD, NEW, 1)
    open(IK, "w").write(s)
    print("v1200 patched")
