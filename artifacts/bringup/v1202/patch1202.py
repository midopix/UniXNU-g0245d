ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IK = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/bsddev/IOKitBSDInit.cpp"
a = open(ARM).read()
if "/* v1202 */" in a:
    print("skip")
else:
    TAIL = ("unsigned long long g0245d_fsc[32][3];      /* v1197 failed syscalls (pid>=2) */\n"
            "char g0245d_fscp[32][40];                 /* v1197 paths */\n"
            "unsigned int g0245d_fsc_n;                /* v1197 */\n"
            "char g0245d_ent[16][40];                  /* v1200 entitlement names */\n"
            "unsigned int g0245d_ent_n;                /* v1200 */\n")
    assert a.count(TAIL) == 1
    a = a.replace(TAIL, "", 1)
    ANCH = "unsigned int g0245d_ga_i, g0245d_ga_n;\n"
    assert a.count(ANCH) == 1
    MOVE = ("unsigned int g0245d_ga_i, g0245d_ga_n;\n"
            "/* v1202: relocated near window start (was past 64KB read window) */\n"
            "unsigned long long g0245d_fsc[32][3];\n"
            "char g0245d_fscp[32][40];\n"
            "unsigned int g0245d_fsc_n;\n"
            "char g0245d_ent[16][40];\n"
            "unsigned int g0245d_ent_n;\n")
    a = a.replace(ANCH, MOVE, 1)
    open(ARM, "w").write(a)

    s = open(IK).read()
    OLD = ("\tkern_return_t ret = amfi->OSEntitlements.queryEntitlementBooleanWithProc(\n"
           "\t\tproc,\n"
           "\t\tentitlement);\n"
           "\n"
           "\tif (ret == KERN_SUCCESS) {\n"
           "\t\treturn true;\n"
           "\t}\n"
           "\n"
           "\treturn false;\n"
           "}\n")
    assert s.count(OLD) == 1, s.count(OLD)
    NEW = ("\tkern_return_t ret = amfi->OSEntitlements.queryEntitlementBooleanWithProc(\n"
           "\t\tproc,\n"
           "\t\tentitlement);\n"
           "\n"
           "\tif (ret == KERN_SUCCESS) {\n"
           "\t\treturn true;\n"
           "\t}\n"
           "\n"
           "\t/* g0245d v1202: AMFI present but query failed (no trust cache in bring-up)\n"
           "\t   -> grant + log name */\n"
           "\treturn g0245d_ent_allow(entitlement) != 0;\n"
           "}\n")
    s = s.replace(OLD, NEW, 1)
    open(IK, "w").write(s)
    print("v1202 patched")
