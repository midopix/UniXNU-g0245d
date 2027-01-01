# -*- coding: utf-8 -*-
# v1056: measure-only boot (preserve the LK/bootloader USB state).
# v1055 taught us:
#   (a) dd dump disabled -> UFS abort / 900E is back (so the dd dump --
#       most likely its flush_dcache64 -- was suppressing the crash);
#   (b) the screen readback block really runs (screen row0 = 0a91 8001),
#       and the qusb2 registers read back with byte-lane replication:
#       PLL_STATUS=0x20 (locked), PORT_POWERDOWN=0x22, TUNE1=f8 ...
# Everything self-programmed (GDSC, clocks, qusb2 init, DWC3 cfg) looks
# textbook, yet the host never saw a pull-up.  The reference we never
# captured: the register state the BOOTLOADER left behind -- fastboot
# over this exact port WORKS.  v1056 snapshots that inherited state
# (d3/q2/wr/gc) into the sahara-readable contig buffer at spa+0x800,
# stores spa in g0245d_ud_pv[35], and RETURNS without touching a single
# USB register, so the host can diff inherited-vs-selfinit.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

if "v1056: measure-only boot" in src:
    print("PATCH1056 SKIP: already applied")
    raise SystemExit(0)

A = ("\t\tfor (k = 0u; k < 36u; k++) {\n"
     "\t\t\tg0245d_ud_pv[k] = d3[ro36[k] / 4u];\n"
     "\t\t}\n")
B = ("\t}\n"
     "\n"
     "\t/* core soft reset: DCTL.CSFTRST (bit30) -> wait until it self-clears */\n")
OLD = A + B
assert src.count(OLD) == 1, "OLD (ro36 entry snapshot) not found: %d" % src.count(OLD)

V = (
"\n"
"\t/* v1056: measure-only boot.  Snapshot the register state the\n"
"\t   bootloader left behind (fastboot over this port WORKS) into the\n"
"\t   sahara-readable contig buffer at spa+0x800, stash spa in pv[35],\n"
"\t   and return WITHOUT touching a single USB register, so the host\n"
"\t   can diff inherited-vs-selfinit.  dd dump stays disabled (v1055)\n"
"\t   so the UFS abort / 900E channel stays open; NO flush_dcache64\n"
"\t   here because it belongs to the (crash-suppressing) dd dump. */\n"
"\t{\n"
"\t\tvm_offset_t sva = 0;\n"
"\t\tuint64_t spa = 0;\n"
"\t\tunsigned int *sd;\n"
"\t\tstatic const unsigned int d3o[36] = {\n"
"\t\t\t0xc110, 0xc12c, 0xc11c, 0xc19c, 0xc60c,\n"
"\t\t\t0xc100, 0xc104, 0xc200, 0xc280, 0xc2c0,\n"
"\t\t\t0xc700, 0xc704, 0xc708, 0xc70c, 0xc720,\n"
"\t\t\t0xc400, 0xc404, 0xc408, 0xc40c,\n"
"\t\t\t0xc140, 0xc144, 0xc148, 0xc14c,\n"
"\t\t\t0xc150, 0xc154, 0xc158, 0xc15c,\n"
"\t\t\t0xc600, 0xc1a0, 0xc1a4, 0xc174,\n"
"\t\t\t0xc170, 0xc118, 0xc108, 0xc10c, 0xc114\n"
"\t\t};\n"
"\t\tstatic const unsigned int gco[24] = {\n"
"\t\t\t0x0f000, 0x0f004, 0x0f008, 0x0f00c, 0x0f010,\n"
"\t\t\t0x0f014, 0x0f018, 0x0f01c, 0x0f020, 0x0f024,\n"
"\t\t\t0x0f028, 0x0f02c, 0x0f030, 0x0f034, 0x0f038,\n"
"\t\t\t0x0f03c, 0x0f040, 0x0f044, 0x0f048, 0x0f04c,\n"
"\t\t\t0x6a004, 0x88018, 0x83018, 0x12038\n"
"\t\t};\n"
"\t\tunsigned int nn, k2;\n"
"\n"
"\t\tif (kmem_alloc_contig(kernel_map, &sva, 0x4000, 0xfffu, 0, 0,\n"
"\t\t    KMA_DATA | KMA_ZERO, VM_KERN_MEMORY_IOKIT) == KERN_SUCCESS &&\n"
"\t\t    sva != 0) {\n"
"\t\t\tppnum_t pn = pmap_find_phys(kernel_pmap, (addr64_t)sva);\n"
"\t\t\tif (pn != 0) {\n"
"\t\t\t\tspa = (uint64_t)pn << PAGE_SHIFT_CONST;\n"
"\t\t\t}\n"
"\t\t}\n"
"\t\tif (spa == 0ull) {\n"
"\t\t\tg0245d_ud_fail = 0xb6u;\n"
"\t\t\tgoto stash;\n"
"\t\t}\n"
"\t\tsd = (unsigned int *)(void *)(sva + 0x800u);\n"
"\t\tsd[0] = 0x53544152u; /* 'RATS' magic */\n"
"\t\tsd[1] = 0x00001056u;\n"
"\t\tsd[2] = (unsigned int)spa;\n"
"\t\tsd[3] = (unsigned int)(spa >> 32);\n"
"\t\tnn = 4u;\n"
"\t\tfor (k2 = 0u; k2 < 36u; k2++) {\n"
"\t\t\tsd[nn + k2] = d3[d3o[k2] / 4u];\n"
"\t\t}\n"
"\t\tnn += 36u;\n"
"\t\tfor (k2 = 0u; k2 < 96u; k2++) {\n"
"\t\t\tsd[nn + k2] = (q2 != 0) ? q2[k2] : 0xdeadbeefu;\n"
"\t\t}\n"
"\t\tnn += 96u;\n"
"\t\tfor (k2 = 0u; k2 < 32u; k2++) {\n"
"\t\t\tsd[nn + k2] = (wr != 0) ? wr[k2] : 0xdeadbeefu;\n"
"\t\t}\n"
"\t\tnn += 32u;\n"
"\t\tfor (k2 = 0u; k2 < 24u; k2++) {\n"
"\t\t\tsd[nn + k2] = gco[k2];\n"
"\t\t}\n"
"\t\tnn += 24u;\n"
"\t\tfor (k2 = 0u; k2 < 24u; k2++) {\n"
"\t\t\tsd[nn + k2] = gc[gco[k2] / 4u];\n"
"\t\t}\n"
"\t\tnn += 24u;\n"
"\t\tsd[nn + 0u] = g0245d_ud_stage;\n"
"\t\tsd[nn + 1u] = 0xa6a6a6a6u;\n"
"\t\tsd[nn + 2u] = 0x6d656173u; /* 'saem' */\n"
"\t\tg0245d_ud_pv[35] = (unsigned int)spa;\n"
"\t\tg0245d_ud_stage = 0x0fu;\n"
"\t\tg0245d_ud_fail = 0xa6u;\n"
"\t\tg0245d_ud_snap(d3, q2, wr, gc);\n"
"\t\treturn;\n"
"\t}\n")

NEW = A + V + B
src = src.replace(OLD, NEW)
open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1056 OK: measure-only LK-state snapshot inserted")
