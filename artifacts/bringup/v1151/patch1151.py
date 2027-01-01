# -*- coding: utf-8 -*-
# v1151: mount the SystemOS cryptex volume (the non-root one of disk0s1/disk1s1)
# read-only under the OS root and hand launchd DYLD_SHARED_CACHE_DIR so dyld
# finds the shared cache.  Additive only: on any miss we unmount and leave
# envp untouched (launchd behaves exactly like v1150 then).
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX = T + "/bsd/kern/kern_exec.c"

# 1) global record array in arm_init.c
s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_sysos" not in s:
    anc = 'unsigned char g0245d_diskhit[8]; /* v1150: /dev/diskN hits */'
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nint g0245d_sysos[24]; /* v1151: [0]ok [1]rootdev [2,3]cand dev [4]pick [5]copyout [6,7]mount rc [8,9]cachefile rc [10]env [11,12]unmount rc */")
    open(ARM, "w", encoding="utf-8").write(s)
    print("arm ok")

# 2) helper function + call site in kern_exec.c
e = open(EX, "r", encoding="utf-8").read()
if "g0245d_systemos_prepare" not in e:
    fn = r'''
/* g0245d v1151: expose the SystemOS cryptex volume to PID 1.
 * Mounts the non-root APFS volume read-only under the OS root and, when the
 * dyld shared cache is found there, hands launchd DYLD_SHARED_CACHE_DIR.
 * On any miss the mount is rolled back and envp stays untouched. */
int
g0245d_systemos_prepare(proc_t p, user_addr_t scratch, user_addr_t *envpp)
{
	extern int g0245d_sysos[24];
	static const char *cand[2] = {"/dev/disk0s1", "/dev/disk1s1"};
	static const char *mps[2] = {"/private/preboot", "/System/Cryptexes/OS"};
	char pathbuf[192];
	uint8_t mount_data[0x150] = {0};
	vnode_t rv = rootvnode, dv = NULLVP, vp = NULLVP;
	mount_t rm = NULL;
	dev_t root_dev = NODEV, cd[2] = {NODEV, NODEV};
	user64_addr_t spec = scratch + 0x160;
	user_addr_t envvec[2];
	uint64_t mflags = MNT_RDONLY;
	uint16_t mmode = 1;
	uint32_t anon = 99;
	int32_t retval = 0;
	int i, m, best = -1, err, mounted = 0;
	struct mount_args mreq;
	struct unmount_args ureq;

	g0245d_sysos[0] = 0;
	rm = vnode_mount(rv);
	if (!rm) { g0245d_sysos[1] = -1; return 0; }
	dv = vfs_devvp(rm);
	root_dev = dv ? vnode_specrdev(dv) : NODEV;
	if (dv) vnode_put(dv);
	g0245d_sysos[1] = (int)root_dev;
	for (i = 0; i < 2; i++) {
		if (vnode_lookup(cand[i], 0, &vp, vfs_context_current()) == 0 && vp != NULLVP) {
			cd[i] = vnode_specrdev(vp);
			vnode_put(vp);
			vp = NULLVP;
		}
		g0245d_sysos[2 + i] = (int)cd[i];
	}
	for (i = 0; i < 2; i++) {
		if (cd[i] != NODEV && cd[i] != root_dev) { best = i; break; }
	}
	g0245d_sysos[4] = best;
	if (best < 0) return 0;
	for (m = 0; m < 2 && !mounted; m++) {
		memset(&mreq, 0, sizeof(mreq));
		memset(mount_data, 0, sizeof(mount_data));
		mreq.type = scratch + 0x100;
		mreq.path = scratch + 0x120;
		mreq.flags = (int)mflags;
		mreq.data = scratch + 0x200;
		memcpy(mount_data, &spec, sizeof(spec));
		memcpy(mount_data + 8, &mflags, sizeof(mflags));
		memcpy(mount_data + 16, &mmode, sizeof(mmode));
		memcpy(mount_data + 0x144, &anon, sizeof(anon));
		memcpy(mount_data + 0x148, &anon, sizeof(anon));
		if (copyout("apfs", mreq.type, 5) != 0 ||
		    copyout(mps[m], mreq.path, strlen(mps[m]) + 1) != 0 ||
		    copyout(cand[best], spec, strlen(cand[best]) + 1) != 0 ||
		    copyout(mount_data, mreq.data, sizeof(mount_data)) != 0) {
			g0245d_sysos[5] = -3;
			return 0;
		}
		err = mount(p, &mreq, &retval);
		g0245d_sysos[6 + m] = err;
		if (err != 0) continue;
		snprintf(pathbuf, sizeof(pathbuf),
		    "%s/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64", mps[m]);
		g0245d_sysos[8 + m] = vnode_lookup(pathbuf, 0, &vp, vfs_context_current());
		if (g0245d_sysos[8 + m] == 0 && vp != NULLVP) {
			vnode_put(vp);
			vp = NULLVP;
			mounted = 1;
			g0245d_sysos[0] = 100 + m;
			snprintf(pathbuf, sizeof(pathbuf),
			    "DYLD_SHARED_CACHE_DIR=%s/System/Library/Caches/com.apple.dyld", mps[m]);
			envvec[0] = scratch + 0x400;
			envvec[1] = USER_ADDR_NULL;
			if (copyout(pathbuf, scratch + 0x400, strlen(pathbuf) + 1) == 0 &&
			    copyout(envvec, scratch + 0x500, sizeof(envvec)) == 0) {
				*envpp = scratch + 0x500;
				g0245d_sysos[10] = 1;
			}
		}
	}
	if (!mounted) {
		for (m = 0; m < 2; m++) {
			if (g0245d_sysos[6 + m] == 0) {
				memset(&ureq, 0, sizeof(ureq));
				ureq.path = scratch + 0x120;
				ureq.flags = 0;
				if (copyout(mps[m], ureq.path, strlen(mps[m]) + 1) == 0) {
					g0245d_sysos[11 + m] = unmount(p, &ureq, &retval);
				}
			}
		}
	}
	return 0;
}
'''
    anc = "#include <sys/reboot.h>"
    assert e.count(anc) == 1, e.count(anc)
    e = e.replace(anc, fn + "\n" + anc)
    anc2 = "\tuser_addr_t init_envp = USER_ADDR_NULL;"
    assert e.count(anc2) == 1, e.count(anc2)
    call = (
        "\tuser_addr_t init_envp = USER_ADDR_NULL;\n"
        "\t{ extern int g0245d_systemos_prepare(proc_t, user_addr_t, user_addr_t *);\n"
        "\t  (void)g0245d_systemos_prepare(p, (user_addr_t)scratch_addr, &init_envp);\n"
        "\t  { extern unsigned int g0245d_ckpt; extern void g0245d_ktok(unsigned int);\n"
        "\t    if (162u > g0245d_ckpt) { g0245d_ckpt = 162u; }\n"
        "\t    g0245d_ktok(162u); } }\n")
    e = e.replace(anc2, call)
    open(EX, "w", encoding="utf-8").write(e)
    print("exec ok")
print("PATCH1151 DONE")
