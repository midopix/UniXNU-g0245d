ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
s = open(ARM).read()
if "(copyin)" in s:
    print("already fixed")
else:
    A = "\t\textern int copyin(user_addr_t, void *, size_t);\n"
    B = ("\t\textern int (copyin)(const user_addr_t, void *, vm_size_t);\n"
         "\t\textern unsigned long long g0245d_pmx[16];\n"
         "\t\textern unsigned int g0245d_pmx_n;\n"
         "\t\textern unsigned long long g0245d_exi[8][5];\n")
    assert s.count(A) == 1, s.count(A)
    s = s.replace(A, B, 1)
    O2 = "g0245d_pmx[4] = (unsigned long long)(unsigned int)copyin((user_addr_t)va1, (void *)(&g0245d_pmx[5]), 64);"
    N2 = "g0245d_pmx[4] = (unsigned long long)(unsigned int)(copyin)((user_addr_t)va1, (void *)(&g0245d_pmx[5]), 64);"
    assert s.count(O2) == 1, s.count(O2)
    s = s.replace(O2, N2, 1)
    O3 = "(void)copyin((user_addr_t)(b + 0x88008ull), (void *)(&g0245d_pmx[13]), 8);"
    N3 = "(void)(copyin)((user_addr_t)(b + 0x88008ull), (void *)(&g0245d_pmx[13]), 8);"
    assert s.count(O3) == 1, s.count(O3)
    s = s.replace(O3, N3, 1)
    open(ARM, "w").write(s)
    print("v1188b fixed")
