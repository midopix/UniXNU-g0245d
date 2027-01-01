p = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
lines = open(p).read().split("\n")
for i in range(6517, 6538):
    print(i+1, repr(lines[i]))
print("---ga_n---")
for i,l in enumerate(lines):
    if "g0245d_ga_i, g0245d_ga_n" in l: print(i+1, repr(l))
