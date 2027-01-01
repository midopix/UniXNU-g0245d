# -*- coding: utf-8 -*-
# v1170 repair: move the upc/ux0 sampling into the same block as _rct and drop
# the conflicting extern decls (the inline accessors are already visible).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"

a = open(ARM, "r", encoding="utf-8").read()
buggy = (
    "\t\t        (unsigned int)((unsigned long)(void *)_rct->continuation & 0xffffffffUL); }\n"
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
if buggy in a:
    fixed = (
        "\t\t        (unsigned int)((unsigned long)(void *)_rct->continuation & 0xffffffffUL);\n"
        "\t\t    { extern unsigned long long g0245d_run_upc4[4];\n"
        "\t\t      extern unsigned int g0245d_run_ux04[4];\n"
        "\t\t      arm_saved_state_t *_uss = _rct->machine.upcb;\n"
        "\t\t      if (_uss != (arm_saved_state_t *)0) {\n"
        "\t\t          g0245d_run_upc4[_ri2] =\n"
        "\t\t              (unsigned long long)get_saved_state_pc(_uss);\n"
        "\t\t          g0245d_run_ux04[_ri2] =\n"
        "\t\t              (unsigned int)get_saved_state_reg(_uss, 0);\n"
        "\t\t      } else {\n"
        "\t\t          g0245d_run_upc4[_ri2] = 0;\n"
        "\t\t          g0245d_run_ux04[_ri2] = 0;\n"
        "\t\t      } } }\n")
    a = a.replace(buggy, fixed)
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: repaired v1170 sampler block (in-scope, no extern redecl)")
elif "g0245d_run_upc4[_ri2] =" in a and "arm_saved_state_t *_uss" in a:
    print("ARM: already repaired, skip")
else:
    raise SystemExit("ARM: buggy block not found - inspect manually")
print("PATCH1170 FIX DONE")
