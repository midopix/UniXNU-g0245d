# v1053: single-variable experiment — restore the v1050-era q2[0x210] out-of-range
# register clear that v1051 removed, keeping every other v1051/v1052 change intact.
# Goal: determine whether THIS write was the trigger of the UFS data abort
# (kernel fault -> watchdog abnormal reset -> bootloader Sahara 900E).
# If 900E returns on next boot -> causality proven + Sahara RAM channel reopens
# (the v1051 dd[] stash dump is still written to evva+0x800 before this point).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM).read()

OLD = ('\t/* v1051: msm8996 qusb2 reg space is only 0x180 wide (dtsi), the\n'
       '\t   old q2[0x210] PWR_CTRL1 clear used a v2-phy offset: dropped. */\n')
NEW = ('\tq2[0x210 / 4] &= ~1u;\t/* PWR_CTRL1.POWR_DOWN (rev2 phys) '
       '-- v1053: restored to test 900E causality */\n')

if src.count(NEW) == 1:
    print("PATCH1053 SKIP: already applied")
    raise SystemExit(0)
assert src.count(OLD) == 1, "OLD (v1051 drop-comment) not found: %d" % src.count(OLD)
src = src.replace(OLD, NEW)
open(ARM, 'w').write(src)
print("PATCH1053 OK: 0x210 write restored (single-variable re-add)")
