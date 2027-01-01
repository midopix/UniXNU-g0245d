ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SL = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm64/sleh.c"
a = open(ARM).read()
if "g0245d_dys" in a:
    print("skip")
else:
    B = "unsigned int g0245d_pei_n;               /* v1193 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + "unsigned long long g0245d_dys[32][4];    /* v1194 window write-faults handed to vm_fault */\nunsigned int g0245d_dys_n;               /* v1194 */\n", 1)
    open(ARM, "w").write(a)

    s = open(SL).read()
    OLD = ("\t\tif ((fault_type & VM_PROT_WRITE) &&\n"
           "\t\t    !is_translation_fault(fault_code)) {\n"
           "\t\t\textern int g0245d_force_write(pmap_t, vm_map_address_t, int);\n"
           "\t\t\textern unsigned int g0245d_eg_n;\n"
           "\t\t\tg0245d_eg_n++;\n"
           "\t\t\tif (g0245d_force_write(map->pmap, vm_fault_addr, 0)) {\n"
           "\t\t\t\treturn;\n"
           "\t\t\t}\n"
           "\t\t}\n")
    assert s.count(OLD) == 1, s.count(OLD)
    NEW = ("\t\tif ((fault_type & VM_PROT_WRITE) &&\n"
           "\t\t    !is_translation_fault(fault_code)) {\n"
           "\t\t\textern int g0245d_force_write(pmap_t, vm_map_address_t, int);\n"
           "\t\t\textern unsigned int g0245d_eg_n;\n"
           "\t\t\textern unsigned long long g0245d_dy[4][2];\n"
           "\t\t\textern unsigned long long g0245d_dys[32][4];\n"
           "\t\t\textern unsigned int g0245d_dy_n, g0245d_dys_n;\n"
           "\t\t\tint _inwin = 0; unsigned int _di;\n"
           "\t\t\t/* v1194: inside a dyld image window do NOT force-write the\n"
           "\t\t\t * shared vnode page in place -- let vm_fault COW it. */\n"
           "\t\t\tfor (_di = 0; _di < 4u && _di < g0245d_dy_n; _di++) {\n"
           "\t\t\t\tif ((unsigned long long)vm_fault_addr >= g0245d_dy[_di][0] &&\n"
           "\t\t\t\t    (unsigned long long)vm_fault_addr < g0245d_dy[_di][1]) {\n"
           "\t\t\t\t\t_inwin = 1;\n"
           "\t\t\t\t}\n"
           "\t\t\t}\n"
           "\t\t\tif (_inwin && g0245d_dys_n < 32u) {\n"
           "\t\t\t\tunsigned int _si = g0245d_dys_n++;\n"
           "\t\t\t\tg0245d_dys[_si][0] = (unsigned long long)vm_fault_addr;\n"
           "\t\t\t\tg0245d_dys[_si][1] = (unsigned long long)fault_type;\n"
           "\t\t\t\tg0245d_dys[_si][2] = (unsigned long long)fault_code;\n"
           "\t\t\t\tg0245d_dys[_si][3] = (unsigned long long)map->pmap;\n"
           "\t\t\t} else {\n"
           "\t\t\t\tg0245d_eg_n++;\n"
           "\t\t\t\tif (g0245d_force_write(map->pmap, vm_fault_addr, 0)) {\n"
           "\t\t\t\t\treturn;\n"
           "\t\t\t\t}\n"
           "\t\t\t}\n"
           "\t\t}\n")
    s = s.replace(OLD, NEW, 1)
    open(SL, "w").write(s)
    print("v1194 patched")
