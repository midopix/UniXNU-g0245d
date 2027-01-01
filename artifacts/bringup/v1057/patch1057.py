# -*- coding: utf-8 -*-
# v1057: full self-init (v1055 flow) + post-init landscape snapshot.
# v1056 measured the LK-inherited state (skip init).  Now capture OUR
# state at the very end (stash:) into a fresh contig buffer with the same
# "RATS" layout, so the two dumps diff directly:
#   - did our QUSB2 reset/init wipe the analogue tuning regs the
#     bootloader left behind (q2 0x00=0x19, 0xb0=0x03, 0xb8=0x04,
#     0xc0=0x10, 0xc4=0x08, 0xe4=0x80, 0xe8=0x03, 0xf4=0x10, 0xfc=0x04,
#     0x74=0x30, 0x4c=0x10, 0x98=0x01, 0x84=0xc3 vs our 0xb3 ...)?
#   - and what did our stage-07/09 writes really leave in d3/gcc/wr?
# Word map from buffer+0x800:
#   [0]=0x53544152 'RATS', [1]=0x1057, [2..3]=buffer PA
#   [4..99]    q2 0x00..0x17c
#   [100..131] wr 0x00..0x7c
#   [132..155] gc values (go2 order)
#   [156..179] gc offsets (go2)
#   [180..215] d3 regs (d3o order)
#   [216]=stage, [217]=fail, [218]=0x6c616e64
# dd dump stays disabled (v1055) and no flush_dcache64 here -> the UFS
# abort / 900E channel stays open.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1057: post-init landscape snapshot" in src:
    print("PATCH1057 SKIP: already applied")
    raise SystemExit(0)

# ---- 0: strip the v1056 measure-only block (it returns before init) ----
i = src.find("\n\t/* v1056: measure-only boot")
j = src.find("\n\t/* core soft reset: DCTL.CSFTRST")
if i != -1:
    assert j != -1 and i < j, "v1056 block end anchor missing"
    src = src[:i] + src[j:]
    print("v1056 measure-only block stripped")

OLD = ("stash:\n"
       "\tg0245d_ud_snap(d3, q2, wr, gc);\n")
assert src.count(OLD) == 1, "OLD (stash label) not found: %d" % src.count(OLD)

V = (
"\n"
"\t/* v1057: post-init landscape snapshot into a fresh contig buffer,\n"
"\t   readable by Sahara after the UFS abort drops us into 900E.\n"
"\t   Same RATS layout as v1056 (which captured the LK-inherited\n"
"\t   state) so the two dumps diff directly.  NO flush_dcache64 here\n"
"\t   (v1055 proved the dd flush was what masked the abort); stores\n"
"\t   age out to DRAM before the abort fires. */\n"
"\t{\n"
"\t\tvm_offset_t nva = 0;\n"
"\t\tuint64_t npa = 0;\n"
"\t\tunsigned int *nd;\n"
"\t\tunsigned int nk;\n"
"\t\tstatic const unsigned int go2[24] = {\n"
"\t\t\t0x0f000, 0x0f004, 0x0f008, 0x0f00c, 0x0f010,\n"
"\t\t\t0x0f014, 0x0f018, 0x0f01c, 0x0f020, 0x0f024,\n"
"\t\t\t0x0f028, 0x0f02c, 0x0f030, 0x0f034, 0x0f038,\n"
"\t\t\t0x0f03c, 0x0f040, 0x0f044, 0x0f048, 0x0f04c,\n"
"\t\t\t0x6a004, 0x88018, 0x83018, 0x12038\n"
"\t\t};\n"
"\t\tstatic const unsigned int d3o2[36] = {\n"
"\t\t\t0xc110, 0xc12c, 0xc11c, 0xc19c, 0xc60c,\n"
"\t\t\t0xc100, 0xc104, 0xc200, 0xc280, 0xc2c0,\n"
"\t\t\t0xc700, 0xc704, 0xc708, 0xc70c, 0xc720,\n"
"\t\t\t0xc400, 0xc404, 0xc408, 0xc40c,\n"
"\t\t\t0xc140, 0xc144, 0xc148, 0xc14c,\n"
"\t\t\t0xc150, 0xc154, 0xc158, 0xc15c,\n"
"\t\t\t0xc600, 0xc1a0, 0xc1a4, 0xc174,\n"
"\t\t\t0xc170, 0xc118, 0xc108, 0xc10c, 0xc114\n"
"\t\t};\n"
"\n"
"\t\tif (kmem_alloc_contig(kernel_map, &nva, 0x4000, 0xfffu, 0, 0,\n"
"\t\t    KMA_DATA | KMA_ZERO, VM_KERN_MEMORY_IOKIT) == KERN_SUCCESS &&\n"
"\t\t    nva != 0) {\n"
"\t\t\tppnum_t npn = pmap_find_phys(kernel_pmap, (addr64_t)nva);\n"
"\t\t\tif (npn != 0) {\n"
"\t\t\t\tnpa = (uint64_t)npn << PAGE_SHIFT_CONST;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tif (npa != 0ull) {\n"
"\t\t\tnd = (unsigned int *)(void *)(nva + 0x800u);\n"
"\t\t\tnd[0] = 0x53544152u; /* 'RATS' magic */\n"
"\t\t\tnd[1] = 0x00001057u;\n"
"\t\t\tnd[2] = (unsigned int)npa;\n"
"\t\t\tnd[3] = (unsigned int)(npa >> 32);\n"
"\t\t\tfor (nk = 0u; nk < 96u; nk++) {\n"
"\t\t\t\tnd[4u + nk] = (q2 != 0) ? q2[nk] : 0xdeadbeefu;\n"
"\t\t\t}\n"
"\t\t\tfor (nk = 0u; nk < 32u; nk++) {\n"
"\t\t\t\tnd[100u + nk] = (wr != 0) ? wr[nk] : 0xdeadbeefu;\n"
"\t\t\t}\n"
"\t\t\tfor (nk = 0u; nk < 24u; nk++) {\n"
"\t\t\t\tnd[132u + nk] = gc[go2[nk] / 4u];\n"
"\t\t\t}\n"
"\t\t\tfor (nk = 0u; nk < 24u; nk++) {\n"
"\t\t\t\tnd[156u + nk] = go2[nk];\n"
"\t\t\t}\n"
"\t\t\tfor (nk = 0u; nk < 36u; nk++) {\n"
"\t\t\t\tnd[180u + nk] = d3[d3o2[nk] / 4u];\n"
"\t\t\t}\n"
"\t\t\tnd[216] = g0245d_ud_stage;\n"
"\t\t\tnd[217] = g0245d_ud_fail;\n"
"\t\t\tnd[218] = 0x6c616e64u; /* 'dnal' */\n"
"\t\t\tg0245d_ud_pv[35] = (unsigned int)npa;\n"
"\t\t}\n"
"\t}\n")

NEW = OLD + V
src = src.replace(OLD, NEW)
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1057 OK: post-init RATS snapshot inserted")
