import sys
F = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/bsd/kern/uipc_mbuf.c"
a = open(F).read()
if "g0245d v1182" in a:
    print("SKIP v1182 already applied"); sys.exit(0)
OLD = ("\tmtc = *PERCPU_GET_MASTER(mbuf_mtypes);\n"
       "\tpercpu_foreach_secondary(mtype, mbuf_mtypes) {\n"
       "\t\tfor (int n = 0; n < MT_MAX; n++) {\n"
       "\t\t\tmtc.cpu_mtypes[n] += mtype->cpu_mtypes[n];\n"
       "\t\t}\n"
       "\t}\n")
assert a.count(OLD) == 1, ("anchor", a.count(OLD))
NEW = ("\tmtc = *PERCPU_GET_MASTER(mbuf_mtypes);\n"
       "\t/* g0245d v1182: with ml_get_cpu_count()==1 cpu_data_startup_init()\n"
       "\t * leaves percpu_base={VM_MAX_KERNEL_ADDRESS,0}; the foreach macro's\n"
       "\t * bounded-pointer compare is compiled signed so the loop still runs\n"
       "\t * once with base=VM_MAX and faults at +0x78.  There are no secondary\n"
       "\t * CPUs in this bring-up: only walk when the range is sane. */\n"
       "\tif (percpu_base.start <= percpu_base.end) {\n"
       "\t\tpercpu_foreach_secondary(mtype, mbuf_mtypes) {\n"
       "\t\t\tfor (int n = 0; n < MT_MAX; n++) {\n"
       "\t\t\t\tmtc.cpu_mtypes[n] += mtype->cpu_mtypes[n];\n"
       "\t\t\t}\n"
       "\t\t}\n"
       "\t}\n")
a = a.replace(OLD, NEW, 1)
open(F, "w").write(a)
print("MBUF: applied v1182 single-cpu percpu_foreach_secondary guard")
