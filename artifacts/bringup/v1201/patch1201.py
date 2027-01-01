SC = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/dev/arm/systemcalls.c"
s = open(SC).read()
if "g0245d_fsc_n++ & 31u" in s:
    print("skip")
else:
    O1 = "\tif (error != 0 && error != ENOENT && pid >= 3) {"
    N1 = "\tif (error != 0 && pid >= 3) {"
    assert s.count(O1) == 1
    s = s.replace(O1, N1, 1)
    O2 = ("\t\tif (g0245d_fsc_n < 32u) {\n"
          "\t\t\tunsigned int fi = g0245d_fsc_n++;")
    N2 = ("\t\tif (1) {\n"
          "\t\t\tunsigned int fi = g0245d_fsc_n++ & 31u;")
    assert s.count(O2) == 1
    s = s.replace(O2, N2, 1)
    open(SC, "w").write(s)
    print("v1201 patched")
