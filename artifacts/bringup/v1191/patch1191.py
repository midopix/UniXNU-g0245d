ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
VMF = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/vm/vm_fault.c"
a = open(ARM).read()
if "g0245d_wfb" in a:
    print("skip")
else:
    B = "unsigned int g0245d_cowf_n;               /* v1190 */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + "unsigned long long g0245d_wfb[128][6];   /* v1191 write-map-over-file ring */\nunsigned int g0245d_wfb_n;               /* v1191 */\n", 1)
    open(ARM, "w").write(a)

    s = open(VMF).read()
    A = "\tfault_type = change_wiring ? VM_PROT_NONE : caller_prot;\n"
    assert s.count(A) == 1, s.count(A)
    HOOK = ("\t{ extern unsigned long long g0245d_wfb[128][6]; extern unsigned int g0245d_wfb_n;\n"
            "\t  if (g0245d_wfb_n < 128u && pmap != kernel_pmap && (prot & VM_PROT_WRITE) &&\n"
            "\t      VM_PAGE_OBJECT(m) != VM_OBJECT_NULL && VM_PAGE_OBJECT(m)->internal == 0) {\n"
            "\t    vm_object_t _wo = VM_PAGE_OBJECT(m); unsigned int _wi = g0245d_wfb_n++;\n"
            "\t    g0245d_wfb[_wi][0] = (unsigned long long)vaddr;\n"
            "\t    g0245d_wfb[_wi][1] = (unsigned long long)(unsigned long)(void *)_wo;\n"
            "\t    g0245d_wfb[_wi][2] = (unsigned long long)(unsigned int)prot | ((unsigned long long)(unsigned int)caller_prot << 32);\n"
            "\t    g0245d_wfb[_wi][3] = (unsigned long long)(unsigned long)(void *)m;\n"
            "\t    g0245d_wfb[_wi][4] = (unsigned long long)(unsigned long)(void *)_wo->shadow;\n"
            "\t    g0245d_wfb[_wi][5] = (unsigned long long)(unsigned long)(void *)_wo->copy; } }\n")
    s = s.replace(A, A + HOOK, 1)
    open(VMF, "w").write(s)
    print("v1191 patched")
