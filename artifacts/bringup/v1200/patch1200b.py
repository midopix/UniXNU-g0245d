ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IK = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/bsddev/IOKitBSDInit.cpp"
a = open(ARM).read()
if "g0245d_ent_allow" in a:
    print("skip")
else:
    B = "unsigned int g0245d_ent_n;                /* v1200 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + ("unsigned int\n"
                          "g0245d_ent_allow(const char *e)\n"
                          "{\n"
                          "\tunsigned int ei; int ek;\n"
                          "\tif (g0245d_ent_n < 16u) { ei = g0245d_ent_n++; ek = 0;\n"
                          "\t\twhile (ek < 39 && e[ek]) { g0245d_ent[ei][ek] = e[ek]; ek++; }\n"
                          "\t\tg0245d_ent[ei][ek] = 0; }\n"
                          "\treturn 1u;\n"
                          "}\n"), 1)
    open(ARM, "w").write(a)

    s = open(IK).read()
    OLD = ("\t\t/* g0245d v1200: no AMFI -> treat all entitlements as granted, log names */\n"
           "\t\t{ extern \"C\" { extern char g0245d_ent[16][40]; extern unsigned int g0245d_ent_n; }\n"
           "\t\t  if (g0245d_ent_n < 16u) { unsigned int ei = g0245d_ent_n++; int ek = 0;\n"
           "\t\t    while (ek < 39 && entitlement[ek]) { g0245d_ent[ei][ek] = entitlement[ek]; ek++; }\n"
           "\t\t    g0245d_ent[ei][ek] = 0; } }\n"
           "\t\treturn true;\n")
    NEW = ("\t\t/* g0245d v1200: no AMFI -> treat all entitlements as granted, log names */\n"
           "\t\treturn g0245d_ent_allow(entitlement) != 0;\n")
    assert s.count(OLD) == 1
    s = s.replace(OLD, NEW, 1)
    D = "extern \"C\" boolean_t\nIOTaskHasEntitlement(task_t task, const char *entitlement)\n{\n"
    assert s.count(D) == 1
    s = s.replace(D, "extern \"C\" unsigned int g0245d_ent_allow(const char *e);\n\n" + D, 1)
    open(IK, "w").write(s)
    print("v1200b patched")
