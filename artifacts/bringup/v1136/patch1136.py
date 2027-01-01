# -*- coding: utf-8 -*-
# v1136: pin down WHO is actually running at the dump.
# v1135 showed: msx err=0 (AMFI fix works) but the system still makes no
# syscalls after tick ~380; the captured new-thread struct read back as all
# zeros; the phase/fault probes keyed on g0245d_it (the bsd_init kernel
# thread terminated at the exec task switch) are probably matching a REUSED
# thread address. New probes:
#  (1) svc_rec: parallel 8-slot ring with the calling thread + tick;
#  (2) vm_fault entry: 4-slot ring of the faulting thread + tick;
#  (3) thread_terminate: 4-slot ring of the THREAD pointer;
#  (4) dump: current thread/task/state/wres/user-pc + raw words of the
#      captured new thread and its task pointer.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VF  = T + "/osfmk/vm/vm_fault.c"
TA  = T + "/osfmk/kern/thread_act.c"
def rd(p): return open(p, "r", encoding="utf-8").read()
def wr(p, s): open(p, "w", encoding="utf-8").write(s)
def rep(s, old, new, tag):
    assert s.count(old) == 1, "%s anchor count=%d" % (tag, s.count(old))
    return s.replace(old, new)

# ---- globals --------------------------------------------------------------
a = rd(ARM)
if "g0245d_dump_curthr64" not in a:
    old = ("unsigned int g0245d_nth_state, g0245d_nth_pri, g0245d_nth_wres,\n"
           "    g0245d_nth_wev, g0245d_nth_cont, g0245d_nth_upc;\n")
    new = old + (
        "/* g0245d v1136: who is actually running at the dump. */\n"
        "unsigned long long g0245d_dump_curthr64, g0245d_dump_curtask64, g0245d_nthr_task64;\n"
        "unsigned int g0245d_dump_cur_state, g0245d_dump_cur_wres, g0245d_dump_cur_upc;\n"
        "unsigned int g0245d_dump_ran, g0245d_nth_ok;\n"
        "unsigned int g0245d_nth_raw[16];\n"
        "unsigned long long g0245d_lsvc_thr[8];\n"
        "unsigned int g0245d_lsvc_tick[8];\n"
        "unsigned long long g0245d_vf_thr4[4];\n"
        "unsigned int g0245d_vf_tick4[4], g0245d_vf_n;\n"
        "unsigned int g0245d_ttrm_rth[4];\n")
    a = rep(a, old, new, "arm globals v1136")
if "g0245d_lsvc_thr[_si]" not in a:
    old = ("\tg0245d_svc_ring[g0245d_svc_ring_n & 7] = (unsigned long)code;\n"
           "\tg0245d_svc_ring_n++;\n"
           "\tg0245d_svc_last_no = (unsigned long)code;\n}\n")
    new = ("\tg0245d_svc_ring[g0245d_svc_ring_n & 7] = (unsigned long)code;\n"
           "\tg0245d_svc_ring_n++;\n"
           "\tg0245d_svc_last_no = (unsigned long)code;\n"
           "\t{ extern unsigned long long g0245d_lsvc_thr[8];\n"
           "\t  extern unsigned int g0245d_lsvc_tick[8];\n"
           "\t  extern unsigned int g0245d_tick_raw;\n"
           "\t  unsigned int _si = (g0245d_svc_ring_n - 1u) & 7u;\n"
           "\t  g0245d_lsvc_thr[_si] =\n"
           "\t      (unsigned long long)(unsigned long)(void *)current_thread();\n"
           "\t  g0245d_lsvc_tick[_si] = g0245d_tick_raw; }\n}\n")
    a = rep(a, old, new, "svc_rec v1136")
if "g0245d_dump_ran = 1u;" not in a:
    old = ("\t\t\t    g0245d_nth_upc = (_gss2 != NULL) ?\n"
           "\t\t\t        (unsigned int)(ml_get_backtrace_pc(_gss2) & 0xffffffffUL) : 0xffffffffu;\n"
           "\t\t    } } }\n")
    new = old + (
        "\t\t{ extern unsigned long long g0245d_dump_curthr64, g0245d_dump_curtask64;\n"
        "\t\t  extern unsigned int g0245d_dump_cur_state, g0245d_dump_cur_wres,\n"
        "\t\t      g0245d_dump_cur_upc, g0245d_dump_ran;\n"
        "\t\t  thread_t _ct = current_thread();\n"
        "\t\t  g0245d_dump_curthr64 =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)_ct;\n"
        "\t\t  g0245d_dump_curtask64 =\n"
        "\t\t      (unsigned long long)(unsigned long)(void *)current_task();\n"
        "\t\t  g0245d_dump_cur_state = (unsigned int)_ct->state;\n"
        "\t\t  g0245d_dump_cur_wres = (unsigned int)_ct->wait_result;\n"
        "\t\t  { struct arm_saved_state *_gss3 = find_user_regs(_ct);\n"
        "\t\t    g0245d_dump_cur_upc = (_gss3 != NULL) ?\n"
        "\t\t        (unsigned int)(ml_get_backtrace_pc(_gss3) & 0xffffffffUL) : 0xffffffffu; }\n"
        "\t\t  g0245d_dump_ran = 1u; }\n"
        "\t\t{ extern unsigned long long g0245d_p1_nthr64, g0245d_nthr_task64;\n"
        "\t\t  extern unsigned int g0245d_nth_ok, g0245d_nth_raw[16];\n"
        "\t\t  if (g0245d_p1_nthr64 != 0ULL &&\n"
        "\t\t      (g0245d_p1_nthr64 >> 40ULL) == 0xffffffULL) {\n"
        "\t\t\t    thread_t _gt3 = (thread_t)(unsigned long)g0245d_p1_nthr64;\n"
        "\t\t\t    unsigned int _wi;\n"
        "\t\t\t    g0245d_nthr_task64 =\n"
        "\t\t\t        (unsigned long long)(unsigned long)(void *)get_threadtask(_gt3);\n"
        "\t\t\t    for (_wi = 0; _wi < 16u; _wi++) {\n"
        "\t\t\t\t    g0245d_nth_raw[_wi] = ((unsigned int *)(void *)_gt3)[_wi];\n"
        "\t\t\t    }\n"
        "\t\t\t    g0245d_nth_ok = 1u;\n"
        "\t\t  } }\n")
    a = rep(a, old, new, "arm dump v1136")
    wr(ARM, a); print("arm ok")

# ---- vm_fault ring ---------------------------------------------------------
v = rd(VF)
if "g0245d_vf_thr4" not in v:
    old = "\t  g0245d_phase_set(30u); }\n"
    new = ("\t  { extern unsigned long long g0245d_vf_thr4[4];\n"
           "\t    extern unsigned int g0245d_vf_tick4[4], g0245d_vf_n;\n"
           "\t    extern unsigned int g0245d_tick_raw;\n"
           "\t    unsigned int _vi = g0245d_vf_n & 3u;\n"
           "\t    g0245d_vf_n++;\n"
           "\t    g0245d_vf_thr4[_vi] =\n"
           "\t        (unsigned long long)(unsigned long)(void *)current_thread();\n"
           "\t    g0245d_vf_tick4[_vi] = g0245d_tick_raw; }\n"
           "\t  g0245d_phase_set(30u); }\n")
    v = rep(v, old, new, "vm_fault v1136")
    wr(VF, v); print("vm_fault ok")

# ---- thread_terminate thread ring ----------------------------------------
t = rd(TA)
if "g0245d_ttrm_rth" not in t:
    old = "\t  g0245d_ttrm_rt[_ri] = g0245d_ttrm_tklo;\n"
    new = (old +
        "\t  { extern unsigned int g0245d_ttrm_rth[4];\n"
        "\t    g0245d_ttrm_rth[_ri] =\n"
        "\t        (unsigned int)((unsigned long)thread & 0xffffffffUL); }\n")
    t = rep(t, old, new, "thread_act v1136")
    wr(TA, t); print("thread_act ok")

print("PATCH1136 DONE")
