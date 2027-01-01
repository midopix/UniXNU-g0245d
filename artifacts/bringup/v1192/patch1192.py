ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
VMF = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/vm/vm_fault.c"
KEX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/kern_exec.c"
a = open(ARM).read()
if "g0245d_dyr" in a:
    print("skip")
else:
    B = "unsigned int g0245d_wfb_n;               /* v1191 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + "unsigned long long g0245d_dyr[128][8];   /* v1192 dyld-window write-map ring */\nunsigned int g0245d_dyr_n;               /* v1192 */\nunsigned long long g0245d_dy[4][2];      /* v1192 dyld windows */\nunsigned int g0245d_dy_n;                /* v1192 */\n", 1)
    open(ARM, "w").write(a)

    k = open(KEX).read()
    A = "\t  g0245d_aii_n++; }\n"
    assert k.count(A) == 1, k.count(A)
    WIN = ("\t  g0245d_aii_n++; }\n"
           "\t{ extern unsigned long long g0245d_dy[4][2];\n"
           "\t  extern unsigned int g0245d_dy_n;\n"
           "\t  unsigned int _di = g0245d_dy_n & 3u;\n"
           "\t  g0245d_dy_n++;\n"
           "\t  g0245d_dy[_di][0] = (unsigned long long)load_result.all_image_info_addr - 0x8c000ull;\n"
           "\t  g0245d_dy[_di][1] = (unsigned long long)load_result.all_image_info_addr + 0x4000ull; }\n")
    k = k.replace(A, WIN, 1)
    open(KEX, "w").write(k)

    s = open(VMF).read()
    A2 = "\tassertf(VM_PAGE_OBJECT(m) != VM_OBJECT_NULL, \"m=%p\", m);\n"
    assert s.count(A2) == 1, s.count(A2)
    HOOK = ("\t{ extern unsigned long long g0245d_dy[4][2]; extern unsigned int g0245d_dy_n, g0245d_dyr_n;\n"
            "\t  extern unsigned long long g0245d_dyr[128][8];\n"
            "\t  if (pmap != kernel_pmap && (prot & VM_PROT_WRITE) && g0245d_dyr_n < 128u && g0245d_dy_n > 0u) {\n"
            "\t    unsigned int _di; int _hit = 0;\n"
            "\t    for (_di = 0; _di < 4u && _di < g0245d_dy_n; _di++) {\n"
            "\t      if ((unsigned long long)vaddr >= g0245d_dy[_di][0] && (unsigned long long)vaddr < g0245d_dy[_di][1]) { _hit = 1; }\n"
            "\t    }\n"
            "\t    if (_hit) {\n"
            "\t      vm_object_t _vo = VM_PAGE_OBJECT(m);\n"
            "\t      unsigned int _ri = g0245d_dyr_n++;\n"
            "\t      g0245d_dyr[_ri][0] = (unsigned long long)vaddr;\n"
            "\t      g0245d_dyr[_ri][1] = (unsigned long long)(unsigned int)prot | ((unsigned long long)(unsigned int)caller_prot << 32);\n"
            "\t      g0245d_dyr[_ri][2] = (unsigned long long)(unsigned long)(void *)m;\n"
            "\t      g0245d_dyr[_ri][3] = (unsigned long long)(unsigned long)(void *)_vo;\n"
            "\t      g0245d_dyr[_ri][4] = _vo ? (unsigned long long)(unsigned long)(void *)_vo->shadow : 0;\n"
            "\t      g0245d_dyr[_ri][5] = _vo ? (unsigned long long)(unsigned long)(void *)_vo->copy : 0;\n"
            "\t      g0245d_dyr[_ri][6] = _vo ? (unsigned long long)_vo->internal : 0;\n"
            "\t      g0245d_dyr[_ri][7] = (unsigned long long)VM_PAGE_GET_PHYS_PAGE(m);\n"
            "\t    } } }\n")
    s = s.replace(A2, HOOK + A2, 1)
    open(VMF, "w").write(s)
    print("v1192 patched")
