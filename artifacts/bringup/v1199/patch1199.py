SC = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/dev/arm/systemcalls.c"
s = open(SC).read()
OLD = "\tif (error != 0 && pid >= 2) {\n\t\textern unsigned long long g0245d_fsc[32][3];"
NEW = "\tif (error != 0 && error != ENOENT && pid >= 3) {\n\t\textern unsigned long long g0245d_fsc[32][3];"
if OLD not in s:
    print("skip")
else:
    assert s.count(OLD) == 1
    s = s.replace(OLD, NEW, 1)
    open(SC, "w").write(s)
    print("v1199 patched")
