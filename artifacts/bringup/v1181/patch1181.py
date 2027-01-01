import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/ubc_subr.c"
a = open(F).read()
if "g0245d v1181" in a:
    print("SKIP v1181 already applied"); sys.exit(0)
OLD = ("\terror = accelerate_entitlement_queries(&tmp_blob);\n"
       "\t{ extern int g0245d_csb[16]; g0245d_csb[10] = error; }\n"
       "\tif (error != 0) {\n"
       "\t\tgoto out;\n"
       "\t}\n")
assert a.count(OLD) == 1, ("anchor", a.count(OLD))
NEW = ("\terror = accelerate_entitlement_queries(&tmp_blob);\n"
       "\t{ extern int g0245d_csb[16]; g0245d_csb[10] = error; }\n"
       "\t/* g0245d v1181: without a real AMFI kext the entitlement\n"
       "\t * accelerator always fails, which kills the whole cs_blob\n"
       "\t * (no blob -> launchd sees csops flags 0x0 and panics with\n"
       "\t * \"boot task is not a platform binary\").  Keep the blob. */\n"
       "\tif (error != 0) {\n"
       "\t\terror = 0;\n"
       "\t}\n"
       "\tif (error != 0) {\n"
       "\t\tgoto out;\n"
       "\t}\n")
a = a.replace(OLD, NEW, 1)
open(F, "w").write(a)
print("UBC: applied v1181 ignore entitlement-accel error")
