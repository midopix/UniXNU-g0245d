ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SG = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/sys_generic.c"
a = open(ARM).read()
if "g0245d_uw" in a:
    print("skip")
else:
    B = "unsigned int g0245d_dstab_n;             /* v1195 total diverted write faults */\n"
    assert a.count(B) == 1
    a = a.replace(B, B + ("char g0245d_uw[24][128];             /* v1196 userland stderr/stdout writes */\n"
                          "unsigned char g0245d_uwl[24];            /* v1196 lengths */\n"
                          "unsigned char g0245d_uwf[24];            /* v1196 fds */\n"
                          "unsigned int g0245d_uw_n;                /* v1196 count */\n"), 1)
    open(ARM, "w").write(a)

    s = open(SG).read()
    OLD = ("int\nwrite_nocancel(struct proc *p, struct write_nocancel_args *uap, user_ssize_t *retval)\n{\n"
           "\treturn write_internal(p, uap->fd, uap->cbuf, uap->nbyte, (off_t)-1, 0,\n"
           "\t           NULL, retval);\n}\n")
    assert s.count(OLD) == 1, s.count(OLD)
    NEW = ("int\nwrite_nocancel(struct proc *p, struct write_nocancel_args *uap, user_ssize_t *retval)\n{\n"
           "\t{ extern char g0245d_uw[24][128]; extern unsigned char g0245d_uwl[24], g0245d_uwf[24];\n"
           "\t  extern unsigned int g0245d_uw_n;\n"
           "\t  if (uap->fd >= 1 && uap->fd <= 2 && g0245d_uw_n < 24u) {\n"
           "\t\t  size_t _l = (size_t)uap->nbyte; int _i = (int)g0245d_uw_n; int _r;\n"
           "\t\t  if (_l > 120u) { _l = 120u; }\n"
           "\t\t  _r = (copyin)((user_addr_t)uap->cbuf, (void *)&g0245d_uw[_i][0], (vm_size_t)_l);\n"
           "\t\t  if (_r == 0) { g0245d_uw[_i][_l] = 0; g0245d_uwl[_i] = (unsigned char)_l;\n"
           "\t\t\t  g0245d_uwf[_i] = (unsigned char)uap->fd; g0245d_uw_n++; } } }\n"
           "\treturn write_internal(p, uap->fd, uap->cbuf, uap->nbyte, (off_t)-1, 0,\n"
           "\t           NULL, retval);\n}\n")
    s = s.replace(OLD, NEW, 1)
    open(SG, "w").write(s)
    print("v1196 patched")
