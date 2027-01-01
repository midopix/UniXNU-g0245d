# -*- coding: utf-8 -*-
# v1085: (A) tidy g0245d_his (two overlapping blocks -> one), (B) add big
# ring g0245d_ring2[1024] + counter g0245d_ring2_n so the 900E window can
# show the last 1024 stamps instead of 28.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "g0245d_ring2" in src:
    print("PATCH1085 SKIP: already applied")
    raise SystemExit(0)

old = '''	{
		extern unsigned int g0245d_ckpt;
		extern unsigned int g0245d_exec_stage;
		g0245d_ud_pv[124] = g0245d_ckpt;
		g0245d_ud_pv[125] = g0245d_exec_stage;
	}
	{
		extern unsigned int g0245d_ckpt;
		extern unsigned int g0245d_boot_max, g0245d_pid1_max, g0245d_exec_stage;
		g0245d_ud_pv[124] = g0245d_ckpt;
		g0245d_ud_pv[125] = g0245d_boot_max;
		g0245d_ud_pv[126] = g0245d_pid1_max;
		g0245d_ud_pv[127] = g0245d_exec_stage;
	}
'''
new = '''	{
		extern unsigned int g0245d_ckpt;
		extern unsigned int g0245d_boot_max, g0245d_pid1_max, g0245d_exec_stage;
		extern unsigned int g0245d_ring2[1024];
		extern unsigned int g0245d_ring2_n;
		g0245d_ud_pv[124] = g0245d_ckpt;
		g0245d_ud_pv[125] = g0245d_boot_max;
		g0245d_ud_pv[126] = g0245d_pid1_max;
		g0245d_ud_pv[127] = g0245d_exec_stage;
		g0245d_ring2_n++;
		g0245d_ring2[g0245d_ring2_n & 1023u] = (unsigned int)(unsigned long)label;
	}
'''
c = src.count(old)
assert c == 1, "anchor blocks count=%d" % c
src = src.replace(old, new)

old2 = '''unsigned int  g0245d_boot_max;   /* v1084: ktok_big max-checkpoint trackers */
unsigned int  g0245d_pid1_max;
'''
new2 = '''unsigned int  g0245d_boot_max;   /* v1084: ktok_big max-checkpoint trackers */
unsigned int  g0245d_pid1_max;
unsigned int  g0245d_ring2[1024]; /* v1085: big trace ring (last 1024 labels) */
unsigned int  g0245d_ring2_n;
'''
c = src.count(old2)
assert c == 1, "anchor defs count=%d" % c
src = src.replace(old2, new2)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1085 OK ring2[1024] added, his blocks merged")
