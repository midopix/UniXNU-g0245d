base = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = base + "/osfmk/arm/arm_init.c"

arm = open(ARM).read()
if "g0245d_pmx" in arm:
    print("ARM skip")
else:
    OLD = "unsigned int g0245d_sdai_n, g0245d_sdai_e; /* v1187 */\n"
    assert arm.count(OLD) == 1
    NEW = (OLD +
           "unsigned long long g0245d_pmx[16];     /* v1188 fault-time pmap/copyin probe */\n"
           "unsigned int g0245d_pmx_n;             /* v1188 */\n")
    arm = arm.replace(OLD, NEW, 1)

    O2 = ("\t\tg0245d_exc_exn4[idx & 3u] = saved_state64(ss)->exception;\n"
          "\t}\n"
          "}\n")
    assert arm.count(O2) == 1, arm.count(O2)
    N2 = ("\t\tg0245d_exc_exn4[idx & 3u] = saved_state64(ss)->exception;\n"
          "\t}\n"
          "\t{\n"
          "\t\textern int copyin(user_addr_t, void *, size_t);\n"
          "\t\tif (g0245d_pmx_n == 0) {\n"
          "\t\t\ttask_t ct = current_task();\n"
          "\t\t\ttask_t lt = (task_t)(uintptr_t)g0245d_exi[0][4];\n"
          "\t\t\tunsigned long long va1 = (unsigned long long)ct->all_image_info_addr;\n"
          "\t\t\tunsigned long long va2 = lt ? (unsigned long long)lt->all_image_info_addr : 0;\n"
          "\t\t\tpmap_paddr_t pa1 = 0, pa2 = 0, pa3 = 0, pa4 = 0;\n"
          "\t\t\tg0245d_pmx[0] = va1;\n"
          "\t\t\tg0245d_pmx[2] = va2;\n"
          "\t\t\tif (va1 != 0) {\n"
          "\t\t\t\t(void)pmap_extract(get_task_pmap(ct), (vm_map_address_t)(va1 & ~0xfffull), &pa1);\n"
          "\t\t\t}\n"
          "\t\t\tif (va2 != 0 && lt != NULL) {\n"
          "\t\t\t\t(void)pmap_extract(get_task_pmap(lt), (vm_map_address_t)(va2 & ~0xfffull), &pa2);\n"
          "\t\t\t}\n"
          "\t\t\tg0245d_pmx[1] = (unsigned long long)pa1;\n"
          "\t\t\tg0245d_pmx[3] = (unsigned long long)pa2;\n"
          "\t\t\tif (va1 != 0) {\n"
          "\t\t\t\tunsigned long long b = va1 - 0x8c000ull;\n"
          "\t\t\t\t(void)pmap_extract(get_task_pmap(ct), (vm_map_address_t)(b + 0x88000ull), &pa3);\n"
          "\t\t\t\tg0245d_pmx[4] = (unsigned long long)(unsigned int)copyin((user_addr_t)va1, (void *)(&g0245d_pmx[5]), 64);\n"
          "\t\t\t\tg0245d_pmx[13] = 0;\n"
          "\t\t\t\t(void)copyin((user_addr_t)(b + 0x88008ull), (void *)(&g0245d_pmx[13]), 8);\n"
          "\t\t\t}\n"
          "\t\t\tif (va2 != 0 && lt != NULL) {\n"
          "\t\t\t\tunsigned long long b2 = va2 - 0x8c000ull;\n"
          "\t\t\t\t(void)pmap_extract(get_task_pmap(lt), (vm_map_address_t)(b2 + 0x88000ull), &pa4);\n"
          "\t\t\t}\n"
          "\t\t\tg0245d_pmx[14] = (unsigned long long)pa3;\n"
          "\t\t\tg0245d_pmx[15] = (unsigned long long)pa4;\n"
          "\t\t\tg0245d_pmx_n++;\n"
          "\t\t}\n"
          "\t}\n"
          "}\n")
    arm = arm.replace(O2, N2, 1)
    open(ARM, "w").write(arm)
    print("ARM: v1188 pmx probe ok")
print("v1188 patch done")
