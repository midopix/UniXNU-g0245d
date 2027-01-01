ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
s = open(ARM).read()
if "pmap_extract(get_task_pmap" not in s:
    print("already rewritten")
else:
    start_mark = "\t{\n\t\textern int (copyin)"
    i = s.find(start_mark)
    assert i > 0, i
    end_mark = "\t\t\tg0245d_pmx_n++;\n\t\t}\n\t}\n"
    j = s.find(end_mark, i)
    assert j > 0, j
    j = j + len(end_mark)
    new = (
"\t{\n"
"\t\textern int (copyin)(const user_addr_t, void *, vm_size_t);\n"
"\t\textern unsigned long long g0245d_pmx[16];\n"
"\t\textern unsigned int g0245d_pmx_n;\n"
"\t\textern unsigned long long g0245d_exi[8][5];\n"
"\t\tif (g0245d_pmx_n == 0) {\n"
"\t\t\ttask_t ct = current_task();\n"
"\t\t\ttask_t lt = (task_t)(uintptr_t)g0245d_exi[0][4];\n"
"\t\t\tunsigned long long va1 = (unsigned long long)ct->all_image_info_addr;\n"
"\t\t\tunsigned long long va2 = lt ? (unsigned long long)lt->all_image_info_addr : 0;\n"
"\t\t\tppnum_t pn1 = 0, pn2 = 0, pn3 = 0, pn4 = 0;\n"
"\t\t\tg0245d_pmx[0] = va1;\n"
"\t\t\tg0245d_pmx[2] = va2;\n"
"\t\t\tif (va1 != 0) {\n"
"\t\t\t\tpn1 = pmap_find_phys(get_task_pmap(ct), (addr64_t)(va1 & ~0xfffull));\n"
"\t\t\t}\n"
"\t\t\tif (va2 != 0 && lt != NULL) {\n"
"\t\t\t\tpn2 = pmap_find_phys(get_task_pmap(lt), (addr64_t)(va2 & ~0xfffull));\n"
"\t\t\t}\n"
"\t\t\tg0245d_pmx[1] = (unsigned long long)pn1;\n"
"\t\t\tg0245d_pmx[3] = (unsigned long long)pn2;\n"
"\t\t\tif (va1 != 0) {\n"
"\t\t\t\tunsigned long long b = va1 - 0x8c000ull;\n"
"\t\t\t\tpn3 = pmap_find_phys(get_task_pmap(ct), (addr64_t)(b + 0x88000ull));\n"
"\t\t\t\tg0245d_pmx[4] = (unsigned long long)(unsigned int)(copyin)((user_addr_t)va1, (void *)(&g0245d_pmx[5]), 64);\n"
"\t\t\t\tg0245d_pmx[13] = 0;\n"
"\t\t\t\t(void)(copyin)((user_addr_t)(b + 0x88008ull), (void *)(&g0245d_pmx[13]), 8);\n"
"\t\t\t}\n"
"\t\t\tif (va2 != 0 && lt != NULL) {\n"
"\t\t\t\tunsigned long long b2 = va2 - 0x8c000ull;\n"
"\t\t\t\tpn4 = pmap_find_phys(get_task_pmap(lt), (addr64_t)(b2 + 0x88000ull));\n"
"\t\t\t}\n"
"\t\t\tg0245d_pmx[14] = (unsigned long long)pn3;\n"
"\t\t\tg0245d_pmx[15] = (unsigned long long)pn4;\n"
"\t\t\tg0245d_pmx_n++;\n"
"\t\t}\n"
"\t}\n")
    s = s[:i] + new + s[j:]
    open(ARM, "w").write(s)
    print("v1188c pmap_find_phys rewrite ok")
