SC = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/dev/arm/systemcalls.c"
s = open(SC).read()
if "g0245d_fsc" in s:
    print("skip")
else:
    ANCH = ("\t\telse { g0245d_vault[1] = (int)uthread->uu_rval[0]; g0245d_vault[4]++; }\n"
            "\t  } }\n"
            "\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);\n")
    assert s.count(ANCH) == 1, s.count(ANCH)
    NEW = ("\t\telse { g0245d_vault[1] = (int)uthread->uu_rval[0]; g0245d_vault[4]++; }\n"
           "\t  } }\n"
           "\t/* g0245d v1198: ring of FAILING syscalls for child processes */\n"
           "\tif (error != 0 && pid >= 2) {\n"
           "\t\textern unsigned long long g0245d_fsc[32][3]; extern unsigned int g0245d_fsc_n;\n"
           "\t\textern char g0245d_fscp[32][40];\n"
           "\t\tif (g0245d_fsc_n < 32u) {\n"
           "\t\t\tunsigned int fi = g0245d_fsc_n++;\n"
           "\t\t\tuser_addr_t up = 0;\n"
           "\t\t\tg0245d_fsc[fi][0] = (unsigned long long)code;\n"
           "\t\t\tg0245d_fsc[fi][1] = (unsigned long long)(unsigned int)error;\n"
           "\t\t\tg0245d_fsc[fi][2] = (unsigned long long)(unsigned int)pid;\n"
           "\t\t\tif (code == 5u || code == 277u || code == 398u || code == 33u ||\n"
           "\t\t\t    code == 12u || code == 59u || code == 167u || code == 394u ||\n"
           "\t\t\t    code == 136u) {\n"
           "\t\t\t\tup = (user_addr_t)uthread->uu_arg[0];\n"
           "\t\t\t} else if (code == 463u || code == 464u || code == 340u ||\n"
           "\t\t\t    code == 341u || code == 188u || code == 339u || code == 466u) {\n"
           "\t\t\t\tup = (user_addr_t)uthread->uu_arg[1];\n"
           "\t\t\t}\n"
           "\t\t\tg0245d_fscp[fi][0] = 0; g0245d_fscp[fi][39] = 0;\n"
           "\t\t\tif (up != 0) {\n"
           "\t\t\t\tif ((copyin)(up, (void *)&g0245d_fscp[fi][0], 39) != 0) {\n"
           "\t\t\t\t\tg0245d_fscp[fi][0] = '?'; g0245d_fscp[fi][1] = 0;\n"
           "\t\t\t\t}\n"
           "\t\t\t}\n"
           "\t\t}\n"
           "\t}\n"
           "\tAUDIT_SYSCALL_EXIT(code, proc, uthread, error);\n")
    s = s.replace(ANCH, NEW, 1)
    open(SC, "w").write(s)
    print("v1198 patched")
