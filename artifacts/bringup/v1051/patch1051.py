# -*- coding: utf-8 -*-
# v1051: (1) drop out-of-range q2[0x210] write (8996 qusb2 reg space is 0x180),
#        (2) strict PLL lock: only PLL_STATUS(0x38) bit5; SE first, then diff retry,
#        (3) pv[35] = evpa so the PC side can Sahara-read the event buffer,
#        (4) stash: full landscape dump into event buffer tail (evva+0x800).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

# ---- 1: remove the out-of-range 0x210 write -------------------------------
OLD1 = '\tq2[0x210 / 4] &= ~1u;\t/* PWR_CTRL1.POWR_DOWN (rev2 phys) */\n'
NEW1 = ('\t/* v1051: msm8996 qusb2 reg space is only 0x180 wide (dtsi), the\n'
        '\t   old q2[0x210] PWR_CTRL1 clear used a v2-phy offset: dropped. */\n')
assert src.count(OLD1) == 1, "OLD1 (0x210 write) not found"
src = src.replace(OLD1, NEW1)

# ---- 2: strict PLL lock with differential retry ---------------------------
OLD2 = ('\t{\n'
        '\t\tuint64_t t0, now;\n'
        '\t\tunsigned int ok = 0u;\n'
        '\n'
        '\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(t0));\n'
        '\t\tfor (;;) {\n'
        '\t\t\tif ((q2[0x38 / 4] & (1u << 5)) != 0u ||\n'
        '\t\t\t    (q2[0x1a0 / 4] & 1u) != 0u) {\n'
        '\t\t\t\tok = 1u;\n'
        '\t\t\t\tbreak;\n'
        '\t\t\t}\n'
        '\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0"\n'
        '\t\t\t    : "=r"(now));\n'
        '\t\t\tif ((now - t0) >= (300ull * 19200ull)) {\n'
        '\t\t\t\tbreak;\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tif (!ok) {\n'
        '\t\t\tg0245d_ud_fail = 0x41u;\n'
        '\t\t\tgoto stash;\n'
        '\t\t}\n'
        '\t}\n')
NEW2 = ('\t{\n'
        '\t\tuint64_t t0, now;\n'
        '\t\tunsigned int ok = 0u;\n'
        '\t\tunsigned int cond = 0u; /* 1=SE lock, 2=diff lock */\n'
        '\n'
        '\t\t/* v1051: accept ONLY the real PLL_STATUS(0x38).PLL_LOCKED.\n'
        '\t\t   The old fallback (0x1a0 bit0) is an 8998-layout register\n'
        '\t\t   and meaningless on msm8996. SE scheme first (dtsi default),\n'
        '\t\t   one differential retry if SE never locks. */\n'
        '\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(t0));\n'
        '\t\tfor (;;) {\n'
        '\t\t\tif ((q2[0x38 / 4] & (1u << 5)) != 0u) {\n'
        '\t\t\t\tok = 1u;\n'
        '\t\t\t\tcond = 1u;\n'
        '\t\t\t\tbreak;\n'
        '\t\t\t}\n'
        '\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0"\n'
        '\t\t\t    : "=r"(now));\n'
        '\t\t\tif ((now - t0) >= (300ull * 19200ull)) {\n'
        '\t\t\t\tbreak;\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tif (!ok) {\n'
        '\t\t\tq2[0x04 / 4] &= ~0x80u; /* differential ref clock */\n'
        '\t\t\tg0245d_ud_ms(5);\n'
        '\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(t0));\n'
        '\t\t\tfor (;;) {\n'
        '\t\t\t\tif ((q2[0x38 / 4] & (1u << 5)) != 0u) {\n'
        '\t\t\t\t\tok = 1u;\n'
        '\t\t\t\t\tcond = 2u;\n'
        '\t\t\t\t\tbreak;\n'
        '\t\t\t\t}\n'
        '\t\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0"\n'
        '\t\t\t\t    : "=r"(now));\n'
        '\t\t\t\tif ((now - t0) >= (300ull * 19200ull)) {\n'
        '\t\t\t\t\tbreak;\n'
        '\t\t\t\t}\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tg0245d_ud_pv[26] = cond;\n'
        '\t\tg0245d_ud_pv[27] = q2[0x38 / 4];\n'
        '\t\tif (!ok) {\n'
        '\t\t\tg0245d_ud_fail = 0x41u;\n'
        '\t\t\tgoto stash;\n'
        '\t\t}\n'
        '\t}\n')
assert src.count(OLD2) == 1, "OLD2 (PLL lock block) not found"
src = src.replace(OLD2, NEW2)

# ---- 3: pv[35] = evpa ----------------------------------------------------
OLD3 = ('\tev = (volatile unsigned int *)(void *)evva;\n'
        '\t__asm__ volatile("dsb sy");\n'
        '\td3[0xc400 / 4] = (unsigned int)(evpa & 0xffffffffull);\n')
NEW3 = ('\tg0245d_ud_pv[35] = (unsigned int)evpa; /* v1051: RAM dump pointer */\n'
        '\tev = (volatile unsigned int *)(void *)evva;\n'
        '\t__asm__ volatile("dsb sy");\n'
        '\td3[0xc400 / 4] = (unsigned int)(evpa & 0xffffffffull);\n')
assert src.count(OLD3) == 1, "OLD3 (ev assignment) not found"
src = src.replace(OLD3, NEW3)

# ---- 4: landscape dump at stash -------------------------------------------
OLD4 = ('\tg0245d_ud_stage = 0x0au;\n'
        'stash:\n'
        '\tg0245d_ud_snap(d3, q2, wr, gc);\n'
        '}\n')
NEW4 = ('\tg0245d_ud_stage = 0x0au;\n'
        'stash:\n'
        '\tg0245d_ud_snap(d3, q2, wr, gc);\n'
        '\t/* v1051: landscape dump into the idle tail of the event buffer\n'
        '\t   (offset 0x800, far past any real events). Word map from 0x800:\n'
        '\t     [0..95]   qusb2 0x00..0x17f (whole 0x180 reg profile)\n'
        '\t     [96..127] wrapper QSCRATCH 0x00..0x7f\n'
        '\t     [128..159] GCC 0x0f000..0x0f07c (USB30 clock block)\n'
        '\t     [160..175] GCC misc usb regs\n'
        '\t     [184..199] GDBGLSP mux sweep (devselect 0..7, mux+lsp pairs)\n'
        '\t     [200] "DUMP" magic, [201] PLL_STATUS, [202] stage, [203] fail,\n'
        '\t     [204] evpa self, [205] 0xc0de1051 */\n'
        '\tif (ev != 0) {\n'
        '\t\tunsigned int *dd = (unsigned int *)(void *)(evva + 0x800u);\n'
        '\t\tunsigned int k;\n'
        '\n'
        '\t\tfor (k = 0u; k < 96u; k++) {\n'
        '\t\t\tif (q2 != 0) {\n'
        '\t\t\t\tdd[k] = q2[k];\n'
        '\t\t\t} else {\n'
        '\t\t\t\tdd[k] = 0xdeadbeefu;\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tfor (k = 0u; k < 32u; k++) {\n'
        '\t\t\tif (wr != 0) {\n'
        '\t\t\t\tdd[96u + k] = wr[k];\n'
        '\t\t\t} else {\n'
        '\t\t\t\tdd[96u + k] = 0xdeadbeefu;\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tfor (k = 0u; k < 32u; k++) {\n'
        '\t\t\tdd[128u + k] = gc[0x3c00u + k];\n'
        '\t\t}\n'
        '\t\t{\n'
        '\t\t\tstatic const unsigned int gm[16] = {\n'
        '\t\t\t\t0xf004, 0xf008, 0xf00c, 0xf010,\n'
        '\t\t\t\t0xf018, 0xf02c, 0xf03c, 0xf014,\n'
        '\t\t\t\t0xf028, 0x83018, 0x88018, 0x6a004,\n'
        '\t\t\t\t0x12038, 0xf000, 0xf01c, 0xf080\n'
        '\t\t\t};\n'
        '\n'
        '\t\t\tfor (k = 0u; k < 16u; k++) {\n'
        '\t\t\t\tdd[160u + k] = gc[gm[k] / 4u];\n'
        '\t\t\t}\n'
        '\t\t}\n'
        '\t\tfor (k = 0u; k < 8u; k++) {\n'
        '\t\t\td3[0xc170 / 4] = (k << 4); /* GDBGLSPMUX.DEVSELECT */\n'
        '\t\t\t__asm__ volatile("dsb sy");\n'
        '\t\t\tdd[184u + 2u * k] = d3[0xc170 / 4];\n'
        '\t\t\tdd[185u + 2u * k] = d3[0xc174 / 4];\n'
        '\t\t}\n'
        '\t\td3[0xc170 / 4] = 0x003f0000u; /* restore boot default mux */\n'
        '\t\tdd[200] = 0x504d5544u; /* "DUMP" */\n'
        '\t\tdd[201] = q2[0x38 / 4];\n'
        '\t\tdd[202] = g0245d_ud_stage;\n'
        '\t\tdd[203] = g0245d_ud_fail;\n'
        '\t\tdd[204] = (unsigned int)evpa;\n'
        '\t\tdd[205] = 0xc0de1051u;\n'
        '\t\tflush_dcache64((addr64_t)evva, 0x1000u, 1);\n'
        '\t}\n'
        '}\n')
assert src.count(OLD4) == 1, "OLD4 (stash tail) not found"
src = src.replace(OLD4, NEW4)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1051 OK: 0x210 dropped, strict PLL lock (SE->diff), pv[35]=evpa, landscape dump")
