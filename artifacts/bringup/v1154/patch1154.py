# -*- coding: utf-8 -*-
# v1154: probe the shared-region syscalls dyld uses to map the dyld cache:
#  [0]=map_and_slide_2_np calls, [1]=files_count, [2]=mappings_count,
#  [3]=kr returned, [4]=slide_amount, [5]=check_np calls, [6]=shared_region!=NULL,
#  [7]=stage marker (2 after files copyin, 3 after mappings copyin, 4 pre-map, 5 post-map)
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VM = T + "/bsd/vm/vm_unix.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_sr" not in s:
    anc = "char g0245d_op_path[12][64];"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nint g0245d_sr[8]; /* v1154: shared-region syscall probe */")
    open(ARM, "w", encoding="utf-8").write(s)
    print("arm ok")

c = open(VM, "r", encoding="utf-8").read()
if "g0245d_sr" not in c:
    # entry counts
    anc = "kern_return_t                 kr = KERN_SUCCESS;\n\n\tfiles_count = uap->files_count;\n\tmappings_count = uap->mappings_count;"
    assert c.count(anc) == 1, ("anc1", c.count(anc))
    c = c.replace(anc, anc + "\n\t{ extern int g0245d_sr[8];\n\t  g0245d_sr[0]++; g0245d_sr[1] = (int)files_count;\n\t  g0245d_sr[2] = (int)mappings_count; g0245d_sr[7] = 1; }")
    # copyin stages
    a2 = "kr = shared_region_copyin(p, uap->files, files_count, sizeof(shared_files[0]), shared_files);"
    assert c.count(a2) == 1, ("anc2", c.count(a2))
    c = c.replace(a2, a2 + "\n\t{ extern int g0245d_sr[8]; g0245d_sr[7] = 2; }")
    a3 = "kr = shared_region_copyin(p, uap->mappings, mappings_count, sizeof(mappings[0]), mappings);"
    assert c.count(a3) == 1, ("anc3", c.count(a3))
    c = c.replace(a3, a3 + "\n\t{ extern int g0245d_sr[8]; g0245d_sr[7] = 3; }")
    # before + after the map call
    a4 = "kr = _shared_region_map_and_slide(p, files_count, shared_files, mappings_count, mappings);"
    assert c.count(a4) == 1, ("anc4", c.count(a4))
    c = c.replace(a4,
        "\t{ extern int g0245d_sr[8]; g0245d_sr[7] = 4; }\n" + a4 +
        "\n\t{ extern int g0245d_sr[8]; g0245d_sr[3] = (int)kr;\n\t  g0245d_sr[4] = (int)slide_amount; g0245d_sr[7] = 5; }")
    # check_np probe
    a5 = "\tshared_region = vm_shared_region_get(task);"
    assert c.count(a5) == 1, ("anc5", c.count(a5))
    c = c.replace(a5, a5 + "\n\t{ extern int g0245d_sr[8];\n\t  g0245d_sr[5]++; g0245d_sr[6] = (shared_region != NULL); }")
    open(VM, "w", encoding="utf-8").write(c)
    print("vm ok")
print("PATCH1154 DONE")
