# -*- coding: utf-8 -*-
# v1149: was the root filesystem mockfs at all?  Count mockfs lookups per
# branch (8 slots) into a window global; plus the read script grabs
# g0245d_rootfs_name (which vfs mounted root) from PA 0xa3179871.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
ARM = T + "/osfmk/arm/arm_init.c"
VN = T + "/bsd/miscfs/mockfs/mockfs_vnops.c"

s = open(ARM, "r", encoding="utf-8").read()
if "g0245d_mock_lk" not in s:
    anc = "unsigned int  g0245d_ring2_n;"
    assert s.count(anc) == 1
    s = s.replace(anc, anc + "\nunsigned int g0245d_mock_lk[8]; /* v1149: mockfs lookup hits per branch */")
    open(ARM, "w", encoding="utf-8").write(s)
    print("arm ok")
else:
    print("arm already")

v = open(VN, "r", encoding="utf-8").read()
branches = [
    ('g0245d_trace("v319 lk sbin");', 0),
    ('g0245d_trace("v319 lk dev");', 1),
    ('g0245d_trace("v319 lk dyld");', 2),
    ('g0245d_trace("v319 lk probe");', 3),
    ('g0245d_trace("v724 lk libsys");', 4),
    ('g0245d_trace("v724 lk libobjc");', 5),
    ('g0245d_trace("v319 lk launchd");', 6),
    ('g0245d_trace("v319 lk enoent");', 7),
]
changed = 0
for pat, idx in branches:
    old = pat + " }"
    new = pat + ' { extern unsigned int g0245d_mock_lk[8]; g0245d_mock_lk[%d]++; } }' % idx
    if new in v:
        continue
    c = v.count(old)
    assert c == 1, (pat, c)
    v = v.replace(old, new)
    changed += 1
if changed:
    open(VN, "w", encoding="utf-8").write(v)
print("vn changed", changed)
print("PATCH1149 DONE")
