import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/ubc_subr.c"
a = open(F).read()
if "g0245d v1179" in a:
    print("SKIP v1179 already applied"); sys.exit(0)

OLD = "\ttmp_blob.csb_flags = cs_flags;\n\ttmp_blob.csb_signer_type = signer_type;\n"
assert a.count(OLD) == 1, ("anchor", a.count(OLD))
NEW = ("\t/* g0245d v1179: without a real AMFI/Apple signature check every\n"
       "\t * exec'd image ends up with plain flags; launchd then kills the\n"
       "\t * boot task (fsck) with \"boot task is not a platform binary\".\n"
       "\t * Mark everything as platform binary for the bring-up. */\n"
       "\tcs_flags |= CS_PLATFORM_BINARY;\n"
       "\ttmp_blob.csb_flags = cs_flags;\n"
       "\ttmp_blob.csb_signer_type = signer_type;\n")
a = a.replace(OLD, NEW, 1)
open(F, "w").write(a)
print("CS: applied v1179 platform-binary flag on exec blobs")
