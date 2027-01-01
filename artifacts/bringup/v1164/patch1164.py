# -*- coding: utf-8 -*-
# v1164: pin down where shared-region mapping returns errno 1.
# g0245d_srm[8]: [0] setup error  [1] rdir_vp  [2] sr_vnode  [3] rootvnode
#  [4] vm_shared_region_map_file kr  [5] map_file_setup kr
#  [6] vm_shared_region_slide kr (fail)  [7] slide index
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VU = T + "/bsd/vm/vm_unix.c"
SR = T + "/osfmk/vm/vm_shared_region.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_srm" not in a:
    old = "int g0245d_csb[16];"
    assert a.count(old) == 1, ("arm", a.count(old))
    a = a.replace(old, old + "\nint g0245d_srm[8];")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: g0245d_srm declared")
else:
    print("ARM: g0245d_srm present")

u = open(VU, "r", encoding="utf-8").read()
if "g0245d_srm[1]" in u:
    print("VU: already patched (v1164), skip")
else:
    old1 = ("\tstruct vnode *sr_vnode = vm_shared_region_root_dir(shared_region);\n"
            "\tif (sr_vnode != NULL ?  rdir_vp != sr_vnode : rdir_vp != rootvnode) {\n")
    assert u.count(old1) == 1, ("vu1", u.count(old1))
    new1 = ("\tstruct vnode *sr_vnode = vm_shared_region_root_dir(shared_region);\n"
            "\t{ extern int g0245d_srm[8];\n"
            "\t  g0245d_srm[1] = (int)(uintptr_t)rdir_vp;\n"
            "\t  g0245d_srm[2] = (int)(uintptr_t)sr_vnode;\n"
            "\t  g0245d_srm[3] = (int)(uintptr_t)rootvnode; }\n"
            "\tif (sr_vnode != NULL ?  rdir_vp != sr_vnode : rdir_vp != rootvnode) {\n")
    u = u.replace(old1, new1)

    old2 = ("\terror = shared_region_map_and_slide_setup(p, files_count,\n"
            "\t    files, mappings_count, mappings,\n"
            "\t    &sr_file_mappings, &shared_region, rdir_vp);\n"
            "\tif (error != 0) {\n")
    assert u.count(old2) == 1, ("vu2", u.count(old2))
    new2 = ("\terror = shared_region_map_and_slide_setup(p, files_count,\n"
            "\t    files, mappings_count, mappings,\n"
            "\t    &sr_file_mappings, &shared_region, rdir_vp);\n"
            "\t{ extern int g0245d_srm[8]; g0245d_srm[0] = error; }\n"
            "\tif (error != 0) {\n")
    u = u.replace(old2, new2)

    old3 = "\tkr = vm_shared_region_map_file(shared_region, files_count, sr_file_mappings);\n\tif (kr != KERN_SUCCESS) {\n"
    assert u.count(old3) == 1, ("vu3", u.count(old3))
    new3 = ("\tkr = vm_shared_region_map_file(shared_region, files_count, sr_file_mappings);\n"
            "\t{ extern int g0245d_srm[8]; g0245d_srm[4] = (int)kr; }\n"
            "\tif (kr != KERN_SUCCESS) {\n")
    u = u.replace(old3, new3)
    open(VU, "w", encoding="utf-8").write(u)
    print("VU: applied v1164 srm probes")

s = open(SR, "r", encoding="utf-8").read()
if "g0245d_srm[5]" in s:
    print("SR: already patched (v1164), skip")
else:
    old4 = ("\tkr = vm_shared_region_map_file_setup(shared_region, sr_file_mappings_count, sr_file_mappings,\n"
            "\t    &mappings_to_slide_cnt, mappings_to_slide, slid_mappings, slid_file_controls,\n"
            "\t    &sfm_min_address, &sfm_max_address, &sr_map, &lowest_unnestable_addr, vmsr_num_slides);\n"
            "\tif (kr != KERN_SUCCESS) {\n")
    assert s.count(old4) == 1, ("sr4", s.count(old4))
    new4 = ("\tkr = vm_shared_region_map_file_setup(shared_region, sr_file_mappings_count, sr_file_mappings,\n"
            "\t    &mappings_to_slide_cnt, mappings_to_slide, slid_mappings, slid_file_controls,\n"
            "\t    &sfm_min_address, &sfm_max_address, &sr_map, &lowest_unnestable_addr, vmsr_num_slides);\n"
            "\t{ extern int g0245d_srm[8]; g0245d_srm[5] = (int)kr; }\n"
            "\tif (kr != KERN_SUCCESS) {\n")
    s = s.replace(old4, new4)

    old5 = ("\t\t    mappings_to_slide[i]->sms_max_prot);\n"
            "\t\tif (kr != KERN_SUCCESS) {\n"
            "\t\t\tSHARED_REGION_TRACE_ERROR(\n")
    assert s.count(old5) == 1, ("sr5", s.count(old5))
    new5 = ("\t\t    mappings_to_slide[i]->sms_max_prot);\n"
            "\t\t{ extern int g0245d_srm[8];\n"
            "\t\t  if (kr != KERN_SUCCESS) { g0245d_srm[6] = (int)kr; g0245d_srm[7] = (int)i; } }\n"
            "\t\tif (kr != KERN_SUCCESS) {\n"
            "\t\t\tSHARED_REGION_TRACE_ERROR(\n")
    s = s.replace(old5, new5)
    open(SR, "w", encoding="utf-8").write(s)
    print("SR: applied v1164 srm probes")
print("PATCH1164 DONE")
