# -*- coding: utf-8 -*-
# v1153: (a) revert DYLD_SHARED_CACHE_DIR to the DIRECTORY (dyld4 source:
#   CacheFinder::cacheDirFD = syscall.open(overrideDir) then openat(fd, "dyld_shared_cache_arm64"));
# (b) trace PID1 open/openat paths into a window ring so the next read shows
#   exactly what dyld tried (ignite, /dev/console, cache dir, etc).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
SC = T + "/bsd/dev/arm/systemcalls.c"
EX = T + "/bsd/kern/kern_exec.c"

# (a) env back to directory
e = open(EX, "r", encoding="utf-8").read()
old = '"DYLD_SHARED_CACHE_DIR=%s/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64", mps[m]);'
new = '"DYLD_SHARED_CACHE_DIR=%s/System/Library/Caches/com.apple.dyld", mps[m]);'
assert e.count(old) == 1
e = e.replace(old, new)
open(EX, "w", encoding="utf-8").write(e)
print("exec env reverted to dir")

# globals
s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_op_n" not in s:
    anc = 'int g0245d_sysos[24];'
    i = s.index(anc)
    j = s.index("\n", i)
    add = ("\nunsigned int g0245d_op_n;\nunsigned int g0245d_op_code[12];\n"
           "unsigned int g0245d_op_dir[12];\nchar g0245d_op_path[12][64];")
    s = s[:j] + add + s[j:]
    open(ARM, "w", encoding="utf-8").write(s)
    print("arm globals ok")

# syscall hook
c = open(SC, "r", encoding="utf-8").read()
if "g0245d_open_rec" not in c:
    fn = '''/* g0245d v1153: ring of PID1 open/openat attempts (dyld cache hunt). */
void
g0245d_open_rec(unsigned int code, unsigned long long a0, unsigned long long a1)
{
	extern unsigned int g0245d_op_n;
	extern unsigned int g0245d_op_code[12];
	extern unsigned int g0245d_op_dir[12];
	extern char g0245d_op_path[12][64];
	unsigned int idx = g0245d_op_n % 12u;
	user_addr_t upath;
	int isat = (code == 463u || code == 464u);

	upath = isat ? (user_addr_t)a1 : (user_addr_t)a0;
	g0245d_op_code[idx] = code;
	g0245d_op_dir[idx] = isat ? (unsigned int)a0 : 0xffffffffu;
	g0245d_op_path[idx][0] = 0;
	if (upath != 0) {
		if (copyin(upath, (void *)g0245d_op_path[idx], 63) != 0) {
			g0245d_op_path[idx][0] = '?';
			g0245d_op_path[idx][1] = 0;
		}
	}
	g0245d_op_path[idx][63] = 0;
	g0245d_op_n++;
}

'''
    anc = "void\nunix_syscall(\n\tstruct arm_saved_state * state,"
    assert c.count(anc) == 1, c.count(anc)
    c = c.replace(anc, fn + anc)
    anc2 = "\tuthread->uu_flag |= UT_NOTCANCELPT;"
    assert c.count(anc2) == 1, c.count(anc2)
    hook = ("\t/* g0245d v1153: PID1 open-family path ring */\n"
            "\tif (proc->p_pid <= 1 && (code == 5u || code == 277u || code == 398u ||\n"
            "\t    code == 463u || code == 464u)) {\n"
            "\t\textern void g0245d_open_rec(unsigned int, unsigned long long, unsigned long long);\n"
            "\t\tg0245d_open_rec((unsigned int)code, (unsigned long long)uthread->uu_arg[0],\n"
            "\t\t    (unsigned long long)uthread->uu_arg[1]);\n"
            "\t}\n")
    c = c.replace(anc2, hook + anc2)
    open(SC, "w", encoding="utf-8").write(c)
    print("syscalls ok")
print("PATCH1153 DONE")
