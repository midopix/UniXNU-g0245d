import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/ubc_subr.c"
a = open(F).read()
OLD = "\tcs_flags |= CS_PLATFORM_BINARY;\n"
if "CS_PLATFORM_BINARY | CS_SIGNED" in a:
    print("SKIP v1183 already applied"); sys.exit(0)
assert a.count(OLD) == 1, ("anchor", a.count(OLD))
NEW = ("\t/* g0245d v1183: CS_SIGNED must be in the flags too: csproc_get_blob()\n"
       "\t * returns NULL unless (p_csflags & CS_SIGNED), so without it csops\n"
       "\t * CS_OPS_STATUS never reports CS_PLATFORM_BINARY and launchd still\n"
       "\t * panics with \"boot task is not a platform binary\". */\n"
       "\tcs_flags |= CS_PLATFORM_BINARY | CS_SIGNED;\n")
a = a.replace(OLD, NEW, 1)
open(F, "w").write(a)
print("CS: applied v1183 CS_SIGNED with platform flag")
