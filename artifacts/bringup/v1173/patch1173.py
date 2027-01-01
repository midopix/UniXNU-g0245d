import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
a = open(F).read()
if "g0245d_run_kpc8" in a:
    print("SKIP v1173 already applied"); sys.exit(0)
old = "\nunsigned int g0245d_run_pcnt, g0245d_run_same_n;\n"
assert a.count(old) == 1, ("defs", a.count(old))
a = a.replace(old, old + ("unsigned long long g0245d_run_kpc8[8];\n"
    "unsigned int g0245d_run_kus8[8], g0245d_run_kn8;\n"
    "unsigned long long g0245d_run_kbase;\n"), 1)
anc = "    unsigned int user, unsigned long long ifp, unsigned long long isp)\n{\n"
assert a.count(anc) == 1, ("anc", a.count(anc))
ins = anc + ("\t{ extern unsigned long long g0245d_run_kpc8[8];\n"
    "\t  extern unsigned int g0245d_run_kus8[8], g0245d_run_kn8;\n"
    "\t  extern unsigned long long g0245d_run_kbase;\n"
    "\t  unsigned int _ki = g0245d_run_kn8 & 7u;\n"
    "\t  g0245d_run_kpc8[_ki] = pc;\n"
    "\t  g0245d_run_kus8[_ki] = (unsigned int)user;\n"
    "\t  if (g0245d_run_kbase == 0) g0245d_run_kbase =\n"
    "\t      (unsigned long long)(unsigned long)(void *)&g0245d_run_kpc8;\n"
    "\t  g0245d_run_kn8++; }\n")
a = a.replace(anc, ins, 1)
open(F, "w").write(a)
print("ARM: applied v1173 kernel interrupted-pc ring")
