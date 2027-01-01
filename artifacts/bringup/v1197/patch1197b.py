ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SG = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/sys_generic.c"
SC = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/dev/arm/systemcalls.c"
a = open(ARM).read()
if "g0245d_fsc[32]" in a:
    print("skip")
else:
    reps = [
        ("char g0245d_uw[24][128];", "char g0245d_uw[4][128];"),
        ("unsigned char g0245d_uwl[24];", "unsigned char g0245d_uwl[4];"),
        ("unsigned char g0245d_uwf[24];", "unsigned char g0245d_uwf[4];"),
        ("unsigned long long g0245d_fsc[64][3];", "unsigned long long g0245d_fsc[32][3];"),
        ("char g0245d_fscp[64][48];", "char g0245d_fscp[32][40];"),
    ]
    for o, n in reps:
        assert a.count(o) == 1, o
        a = a.replace(o, n, 1)
    open(ARM, "w").write(a)

    s = open(SG).read()
    s = s.replace("extern char g0245d_uw[24][128]; extern unsigned char g0245d_uwl[24], g0245d_uwf[24];",
                  "extern char g0245d_uw[4][128]; extern unsigned char g0245d_uwl[4], g0245d_uwf[4];")
    s = s.replace("g0245d_uw_n < 24u", "g0245d_uw_n < 4u")
    open(SG, "w").write(s)

    t = open(SC).read()
    t = t.replace("extern unsigned long long g0245d_fsc[64][3]; extern unsigned int g0245d_fsc_n;",
                  "extern unsigned long long g0245d_fsc[32][3]; extern unsigned int g0245d_fsc_n;")
    t = t.replace("extern char g0245d_fscp[64][48];", "extern char g0245d_fscp[32][40];")
    t = t.replace("if (g0245d_fsc_n < 64u) {", "if (g0245d_fsc_n < 32u) {")
    t = t.replace("g0245d_fscp[fi][0] = 0; g0245d_fscp[fi][47] = 0;", "g0245d_fscp[fi][0] = 0; g0245d_fscp[fi][39] = 0;")
    t = t.replace("if ((copyin)(up, (void *)&g0245d_fscp[fi][0], 40) != 0) {", "if ((copyin)(up, (void *)&g0245d_fscp[fi][0], 39) != 0) {")
    open(SC, "w").write(t)
    print("v1197b shrunk")
