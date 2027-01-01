# -*- coding: utf-8 -*-
# v1150: which /dev/diskN sM nodes exist at load_init_program time?
# (we need the SystemOS volume's device path to mount it + point dyld at its
# shared cache). Pure probe: vnode_lookup candidates, record hits in window.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
EX = T + "/bsd/kern/kern_exec.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_devhit" not in s:
    anc = "unsigned int g0245d_mock_lk[8];"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nunsigned char g0245d_devhit[32]; /* v1150: /dev/diskNsM hits: [N*4+(M-1)] */\nunsigned char g0245d_diskhit[8]; /* v1150: /dev/diskN hits */")
    open(ARM, "w", encoding="utf-8").write(s)
    print("arm ok")

e = open(EX, "r", encoding="utf-8").read()
if "g0245d_devhit" not in e:
    anc = '\tboot_progress_stage("load_init_program enter");'
    assert e.count(anc) == 1, e.count(anc)
    probe = (
        '\t{ extern unsigned char g0245d_devhit[32], g0245d_diskhit[8];\n'
        '\t  extern int vnode_lookup(const char *, int, vnode_t *, vfs_context_t);\n'
        '\t  char nb[32];\n'
        '\t  int i, j;\n'
        '\t  for (i = 0; i < 8; i++) {\n'
        '\t\t  vnode_t vp = NULLVP;\n'
        '\t\t  snprintf(nb, sizeof(nb), "/dev/disk%d", i);\n'
        '\t\t  if (vnode_lookup(nb, 0, &vp, vfs_context_current()) == 0 && vp) {\n'
        '\t\t\t  g0245d_diskhit[i] = 1; vnode_put(vp);\n'
        '\t\t  }\n'
        '\t  }\n'
        '\t  for (i = 0; i < 8; i++) {\n'
        '\t\t  for (j = 1; j <= 4; j++) {\n'
        '\t\t\t  vnode_t vp = NULLVP;\n'
        '\t\t\t  snprintf(nb, sizeof(nb), "/dev/disk%ds%d", i, j);\n'
        '\t\t\t  if (vnode_lookup(nb, 0, &vp, vfs_context_current()) == 0 && vp) {\n'
        '\t\t\t\t  g0245d_devhit[i * 4 + (j - 1)] = 1; vnode_put(vp);\n'
        '\t\t\t  }\n'
        '\t\t  }\n'
        '\t  } }\n')
    e = e.replace(anc, anc + "\n" + probe)
    open(EX, "w", encoding="utf-8").write(e)
    print("exec ok")
print("PATCH1150 DONE")
