p = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
lines = open(p).read().split("\n")
for i in range(6505, 6520):
    print(i+1, repr(lines[i]))
