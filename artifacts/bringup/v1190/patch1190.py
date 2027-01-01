import sys
VMF = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/vm/vm_fault.c"
s = open(VMF).read()
if "g0245d_cowf" in s:
    print("skip")
    sys.exit(0)

# defs after the existing phase_set extern line
DEFS = ("extern void g0245d_phase_set(unsigned int);  /* G0245D_V892 */\n"
        "unsigned long long g0245d_cowf[128][6];   /* v1190 COW decision ring */\n"
        "unsigned int g0245d_cowf_n;               /* v1190 */\n")
assert s.count("extern void g0245d_phase_set(unsigned int);  /* G0245D_V892 */\n") == 1
s = s.replace("extern void g0245d_phase_set(unsigned int);  /* G0245D_V892 */\n", DEFS, 1)

def hook_full(br):
    return ("\t\t\t{ extern unsigned long long g0245d_cowf[128][6]; extern unsigned int g0245d_cowf_n;\n"
            "\t\t\t  if (g0245d_cowf_n < 128u && map != kernel_map &&\n"
            "\t\t\t      (object->internal == 0 || object->shadow != VM_OBJECT_NULL || object->copy != VM_OBJECT_NULL) &&\n"
            "\t\t\t      (cur_object == VM_OBJECT_NULL || cur_object == object || cur_object->internal == 0 ||\n"
            "\t\t\t       cur_object->shadow != VM_OBJECT_NULL || cur_object->copy != VM_OBJECT_NULL)) {\n"
            "\t\t\t    unsigned int _ci = g0245d_cowf_n++;\n"
            "\t\t\t    g0245d_cowf[_ci][0] = (unsigned long long)vaddr;\n"
            "\t\t\t    g0245d_cowf[_ci][1] = (unsigned long long)(unsigned long)(void *)object;\n"
            "\t\t\t    g0245d_cowf[_ci][2] = (unsigned long long)(unsigned long)(void *)cur_object;\n"
            "\t\t\t    g0245d_cowf[_ci][3] = (unsigned long long)(unsigned long)(void *)object->copy;\n"
            "\t\t\t    g0245d_cowf[_ci][4] = (unsigned long long)(unsigned long)(void *)(cur_object ? cur_object->copy : 0);\n"
            "\t\t\t    g0245d_cowf[_ci][5] = ((unsigned long long)%du << 32) | (unsigned long long)(unsigned int)fault_type; } }\n" % br)

def hook_top(br):
    return ("\t{ extern unsigned long long g0245d_cowf[128][6]; extern unsigned int g0245d_cowf_n;\n"
            "\t  if (g0245d_cowf_n < 128u && map != kernel_map && object->copy != VM_OBJECT_NULL &&\n"
            "\t      (object->internal == 0 || object->shadow != VM_OBJECT_NULL)) {\n"
            "\t    unsigned int _ci = g0245d_cowf_n++;\n"
            "\t    g0245d_cowf[_ci][0] = (unsigned long long)vaddr;\n"
            "\t    g0245d_cowf[_ci][1] = (unsigned long long)(unsigned long)(void *)object;\n"
            "\t    g0245d_cowf[_ci][2] = 0;\n"
            "\t    g0245d_cowf[_ci][3] = (unsigned long long)(unsigned long)(void *)object->copy;\n"
            "\t    g0245d_cowf[_ci][4] = 0;\n"
            "\t    g0245d_cowf[_ci][5] = ((unsigned long long)%du << 32) | (unsigned long long)(unsigned int)fault_type; } }\n" % br)

# D: copy-delay entry goto
A_D = ("\tif (object->copy_strategy == MEMORY_OBJECT_COPY_DELAY &&\n"
       "\t    object->copy != VM_OBJECT_NULL && (fault_type & VM_PROT_WRITE)) {\n"
       "\t\tgoto handle_copy_delay;\n\t}\n")
assert s.count(A_D) == 1, ("D", s.count(A_D))
s = s.replace(A_D, A_D.replace("\t\tgoto handle_copy_delay;", hook_top(4) + "\t\tgoto handle_copy_delay;"), 1)

# A: fast path no-COW bypass
A_A = ("\t\t\tif (object == cur_object && object->copy == VM_OBJECT_NULL) {\n"
       "\t\t\t\tgoto FastPmapEnter;\n\t\t\t}\n")
assert s.count(A_A) == 1, ("A", s.count(A_A))
s = s.replace(A_A, A_A.replace("\t\t\t\tgoto FastPmapEnter;", hook_full(1) + "\n\t\t\t\tgoto FastPmapEnter;"), 1)

# B: copy-on-write fault branch
A_B = ("\t\t\t/*\n\t\t\t * COPY ON WRITE FAULT\n\t\t\t */\n"
       "\t\t\tassert(object_lock_type == OBJECT_LOCK_EXCLUSIVE);\n")
assert s.count(A_B) == 1, ("B", s.count(A_B))
s = s.replace(A_B, A_B + hook_full(2) + "\n", 1)

# C: push to copy object -> slow path
A_C = ("\t\t\tif (cur_object == object) {\n"
       "\t\t\t\t/*\n\t\t\t\t * must take the slow path to\n\t\t\t\t * deal with the copy push\n\t\t\t\t */\n"
       "\t\t\t\tbreak;\n\t\t\t}\n")
assert s.count(A_C) == 1, ("C", s.count(A_C))
s = s.replace(A_C, A_C.replace("\t\t\tbreak;", hook_full(3) + "\n\t\t\tbreak;"), 1)

open(VMF, "w").write(s)
print("v1190 patched vm_fault.c")
