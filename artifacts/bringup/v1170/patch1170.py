# -*- coding: utf-8 -*-
# v1170: (a) per-tick user PC + x0 for the interrupted thread (is PID1 spinning
#            or crunching?), (b) vm_fault address ring (marching vs same page).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VMF = T + "/osfmk/vm/vm_fault.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_run_upc4" in a:
    print("ARM already patched (v1170), skip")
else:
    old = "unsigned int g0245d_run_state4[4], g0245d_run_cont4[4];\nunsigned long long g0245d_ktask64;"
    assert a.count(old) == 1, ("arm defs", a.count(old))
    a = a.replace(old, "unsigned int g0245d_run_state4[4], g0245d_run_cont4[4];\nunsigned long long g0245d_run_upc4[4];\nunsigned int g0245d_run_ux04[4];\nunsigned long long g0245d_ktask64;")
    old2 = ("\t\t    g0245d_run_cont4[_ri2] =\n"
            "\t\t        (unsigned int)((unsigned long)(void *)_rct->continuation & 0xffffffffUL); }\n")
    assert a.count(old2) == 1, ("arm sampler", a.count(old2))
    new2 = old2 + (
        "\t\t    { extern unsigned long long g0245d_run_upc4[4];\n"
        "\t\t      extern unsigned int g0245d_run_ux04[4];\n"
        "\t\t      extern unsigned long long get_saved_state_pc(const void *);\n"
        "\t\t      extern unsigned long long get_saved_state_reg(const void *, unsigned);\n"
        "\t\t      void *_uss = (void *)_rct->machine.upcb;\n"
        "\t\t      if (_uss != (void *)0) {\n"
        "\t\t          g0245d_run_upc4[_ri2] =\n"
        "\t\t              get_saved_state_pc(_uss) & 0xffffffffffffULL;\n"
        "\t\t          g0245d_run_ux04[_ri2] =\n"
        "\t\t              (unsigned int)get_saved_state_reg(_uss, 0);\n"
        "\t\t      } else {\n"
        "\t\t          g0245d_run_upc4[_ri2] = 0;\n"
        "\t\t          g0245d_run_ux04[_ri2] = 0;\n"
        "\t\t      } }\n")
    a = a.replace(old2, new2)
    old3 = "unsigned long long g0245d_vf_thr4[4];\n"
    assert a.count(old3) == 1, ("arm vf defs", a.count(old3))
    a = a.replace(old3, old3 + "unsigned long long g0245d_vf_va4[4];\n")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: applied v1170 upc/ux0 + vf_va decls")

v = open(VMF, "r", encoding="utf-8").read()
if "g0245d_vf_va4" in v:
    print("VMF already patched (v1170), skip")
else:
    old = "\t    g0245d_vf_tick4[_vi] = g0245d_tick_raw; }\n"
    assert v.count(old) == 1, ("vmf", v.count(old))
    v = v.replace(old,
        "\t    g0245d_vf_tick4[_vi] = g0245d_tick_raw;\n"
        "\t    { extern unsigned long long g0245d_vf_va4[4];\n"
        "\t      g0245d_vf_va4[_vi] = (unsigned long long)vaddr; } }\n")
    open(VMF, "w", encoding="utf-8").write(v)
    print("VMF: applied v1170 vf_va probe")
print("PATCH1170 DONE")
