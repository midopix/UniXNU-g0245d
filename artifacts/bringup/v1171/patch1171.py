# -*- coding: utf-8 -*-
# v1171:
#  (1) exception_triage: ring of {exc, code0, code1lo, task, thread, tick, code1hi}
#      -> is PID1 livelocked on repeated EXC_BAD_ACCESS at _map_images_nolock?
#  (2) per-tick sampler: also record x21 (image countdown) and x22 (image hdr)
#      -> is the image loop decrementing (procrustes) or wrapped?
#  (3) exit1: record PID1 exit rv (did the runtime finally die or spin forever?)
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EXC = T + "/osfmk/kern/exception.c"
KEX = T + "/bsd/kern/kern_exit.c"

a = open(ARM, "r", encoding="utf-8").read()
if "g0245d_exc_n" in a:
    print("ARM already patched (v1171), skip")
else:
    old = "unsigned long long g0245d_run_upc4[4];\nunsigned int g0245d_run_ux04[4];\n"
    assert a.count(old) == 1, ("arm defs", a.count(old))
    a = a.replace(old, old +
        "unsigned long long g0245d_run_g21[4], g0245d_run_g22[4];\n"
        "int g0245d_p1die[8];\n"
        "unsigned int g0245d_exc[32], g0245d_exc_n;\n")
    old2 = ("\t\t          g0245d_run_ux04[_ri2] =\n"
            "\t\t              (unsigned int)get_saved_state_reg(_uss, 0);\n")
    assert a.count(old2) == 1, ("arm samp1", a.count(old2))
    a = a.replace(old2, old2 +
        "\t\t          { extern unsigned long long g0245d_run_g21[4], g0245d_run_g22[4];\n"
        "\t\t            g0245d_run_g21[_ri2] = get_saved_state_reg(_uss, 21);\n"
        "\t\t            g0245d_run_g22[_ri2] = get_saved_state_reg(_uss, 22); }\n")
    old3 = ("\t\t          g0245d_run_upc4[_ri2] = 0;\n"
            "\t\t          g0245d_run_ux04[_ri2] = 0;\n")
    assert a.count(old3) == 1, ("arm samp2", a.count(old3))
    a = a.replace(old3, old3 +
        "\t\t          { extern unsigned long long g0245d_run_g21[4], g0245d_run_g22[4];\n"
        "\t\t            g0245d_run_g21[_ri2] = 0;\n"
        "\t\t            g0245d_run_g22[_ri2] = 0; }\n")
    open(ARM, "w", encoding="utf-8").write(a)
    print("ARM: applied v1171 defs + sampler x21/x22")

e = open(EXC, "r", encoding="utf-8").read()
if "g0245d_exc_n++" in e:
    print("EXC already patched (v1171), skip")
else:
    old = ("\tthread_t thread = current_thread();\n"
           "\ttask_t   task   = current_task();\n"
           "\n"
           "\tassert(codeCnt > 0);\n")
    assert e.count(old) == 1, ("exc anchor", e.count(old))
    e = e.replace(old, old +
        "\t{ extern unsigned int g0245d_exc[32], g0245d_exc_n, g0245d_tick_raw;\n"
        "\t  unsigned int _ei2 = g0245d_exc_n & 3u;\n"
        "\t  g0245d_exc_n++;\n"
        "\t  g0245d_exc[_ei2 * 8 + 0] = (unsigned int)exception;\n"
        "\t  g0245d_exc[_ei2 * 8 + 1] = (unsigned int)((unsigned long long)code[0] & 0xffffffffULL);\n"
        "\t  g0245d_exc[_ei2 * 8 + 2] = (unsigned int)(codeCnt > 1 ? ((unsigned long long)code[1] & 0xffffffffULL) : 0);\n"
        "\t  g0245d_exc[_ei2 * 8 + 3] = (unsigned int)(unsigned long)(void *)task;\n"
        "\t  g0245d_exc[_ei2 * 8 + 4] = (unsigned int)(unsigned long)(void *)thread;\n"
        "\t  g0245d_exc[_ei2 * 8 + 5] = g0245d_tick_raw;\n"
        "\t  g0245d_exc[_ei2 * 8 + 6] = (unsigned int)(codeCnt > 1 ? (((unsigned long long)code[1] >> 32) & 0xffffffffULL) : 0);\n"
        "\t  g0245d_exc[_ei2 * 8 + 7] = codeCnt; }\n")
    open(EXC, "w", encoding="utf-8").write(e)
    print("EXC: applied v1171 exception ring")

k = open(KEX, "r", encoding="utf-8").read()
if "g0245d_p1die[0]" in k:
    print("KEX already patched (v1171), skip")
else:
    old = ("exit1(proc_t p, int rv, int *retval)\n"
           "{\n"
           "\treturn exit1_internal(p, rv, retval, FALSE, TRUE, 0);\n")
    assert k.count(old) == 1, ("kex anchor", k.count(old))
    k = k.replace(old,
        "exit1(proc_t p, int rv, int *retval)\n"
        "{\n"
        "\tif (p != PROC_NULL && p->p_pid == 1) {\n"
        "\t\textern int g0245d_p1die[8];\n"
        "\t\textern unsigned int g0245d_tick_raw;\n"
        "\t\tg0245d_p1die[0] = 1;\n"
        "\t\tg0245d_p1die[1] = rv;\n"
        "\t\tg0245d_p1die[2] = (int)g0245d_tick_raw;\n"
        "\t\tg0245d_p1die[3] = (int)p->p_pid;\n"
        "\t\tg0245d_p1die[4]++;\n"
        "\t}\n"
        "\treturn exit1_internal(p, rv, retval, FALSE, TRUE, 0);\n")
    open(KEX, "w", encoding="utf-8").write(k)
    print("KEX: applied v1171 exit1 PID1 probe")
print("PATCH1171 DONE")
