# -*- coding: utf-8 -*-
# v1074: make the Sahara window informative WITHOUT an abort:
#  1) arm_init.c: g0245d_his() RAM ring -- every trace stamps pv[] with the
#     label pointer + literal text tail; arm_init entry revives pv[0] magic.
#  2) osfmk/kern/debug.c panic(): capture marker + first 24 bytes of the
#     panic format string into pv[5], pv[8..13]; stamp the ring.
#  3) sleh.c handle_kernel_abort: stamp the ring too ("v1074 abort").
#  4) NativeUfs8996.cpp: milestones around both OSTypeAlloc(NativeUfsBlock)
#     sites and both ::start entries -> pv[6] ('QR' codes).
# Ring layout (pv indices): 0 magic, 2 ver, 3 arm entries, 5 panic marker,
# 8..13 panic text, 88 marker 0xa0b71074, 89 count, 90..117 label ptrs,
# 118 last label ptr, 119..123 last label text.  40..87 keep abort boxes.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
SLEH = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm64/sleh.c"
DBG  = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/kern/debug.c"
DRV  = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"

def patch(path, pairs, tag):
    src = open(path, "r", encoding="utf-8").read()
    if tag in src:
        print("PATCH1074 SKIP (%s already in %s)" % (tag, path.rsplit('/', 1)[-1]))
        return
    for old, new in pairs:
        n = src.count(old)
        assert n == 1, "%s: anchor count=%d for %r" % (path.rsplit('/',1)[-1], n, old[:60])
        src = src.replace(old, new)
    open(path, "w", encoding="utf-8").write(src)
    print("PATCH1074 OK %s (%d sites)" % (path.rsplit('/', 1)[-1], len(pairs)))

HIS_DEF = (
"/* g0245d v1074: RAM stage ring -- every trace stamps g0245d_ud_pv so the\n"
" * Sahara/900E window shows how far the boot moved even with the USB probe\n"
" * parked and no abort: ring slots hold label pointers (resolvable against\n"
" * kernel.macho), the tail keeps the last label's literal text. */\n"
"void\n"
"g0245d_his(const char *label)\n"
"{\n"
"\tunsigned int    t, k, v;\n"
"\n"
"\tif (label == 0) {\n"
"\t\tlabel = \"(null)\";\n"
"\t}\n"
"\tg0245d_ud_pv[0]  = 0x5533270au;\n"
"\tg0245d_ud_pv[2]  = 0x01074000u;\n"
"\tg0245d_ud_pv[88] = 0xa0b71074u;\n"
"\tg0245d_ud_pv[89] += 1;\n"
"\tg0245d_ud_pv[90 + (g0245d_ud_pv[89] % 28u)] = (unsigned int)(unsigned long)label;\n"
"\tg0245d_ud_pv[118] = (unsigned int)(unsigned long)label;\n"
"\tfor (t = 0; t < 5; t++) {\n"
"\t\tv = 0;\n"
"\t\tfor (k = 0; k < 4; k++) {\n"
"\t\t\tunsigned char c = (unsigned char)label[t * 4 + k];\n"
"\t\t\tif (c == 0) {\n"
"\t\t\t\tbreak;\n"
"\t\t\t}\n"
"\t\t\tv |= ((unsigned int)c) << (8 * k);\n"
"\t\t}\n"
"\t\tg0245d_ud_pv[119 + t] = v;\n"
"\t\tif (v == 0) {\n"
"\t\t\tbreak;\n"
"\t\t}\n"
"\t}\n"
"}\n"
"\n"
)

patch(ARM, [
    ("/* g0245d v236: label + one index, used to log walk progress. */\n",
     HIS_DEF + "/* g0245d v236: label + one index, used to log walk progress. */\n"),
    ("g0245d_trace_u(const char *label, unsigned int value)\n{\n",
     "g0245d_trace_u(const char *label, unsigned int value)\n{\n\tg0245d_his(label);\n"),
    ("g0245d_trace_lit(const char *s)\n{\n",
     "g0245d_trace_lit(const char *s)\n{\n\tg0245d_his(s);\n"),
    ("g0245d_tracev(const char *label, unsigned long long value)\n{\n",
     "g0245d_tracev(const char *label, unsigned long long value)\n{\n\tg0245d_his(label);\n"),
    ("g0245d_trace_seg(const char *label, const char *segname)\n{\n",
     "g0245d_trace_seg(const char *label, const char *segname)\n{\n\tg0245d_his(label);\n"),
    ("arm_init(\n\tboot_args       *args)\n{\n",
     "arm_init(\n\tboot_args       *args)\n{\n\t{ extern unsigned int g0245d_ud_pv[128];\n\t  g0245d_ud_pv[0] = 0x5533270au;\n\t  g0245d_ud_pv[3] = g0245d_ud_pv[3] + 1u; }\n"),
], "g0245d v1074: RAM stage ring")

PANIC_HOOK = (
"panic(const char *str, ...)\n"
"{\n"
"\t{ extern void g0245d_his(const char *);\n"
"\t  extern unsigned int g0245d_ud_pv[128];\n"
"\t  unsigned int t1;\n"
"\t  g0245d_ud_pv[5] = 0x6e617081u; /* v1074: 'pan' marker */\n"
"\t  if (str != 0) {\n"
"\t\t  for (t1 = 0; t1 < 6u; t1++) {\n"
"\t\t\t  unsigned int k1, v1 = 0u;\n"
"\t\t\t  for (k1 = 0; k1 < 4u; k1++) {\n"
"\t\t\t\t  unsigned char c1 = (unsigned char)str[t1 * 4u + k1];\n"
"\t\t\t\t  if (c1 == 0u) { break; }\n"
"\t\t\t\t  v1 |= ((unsigned int)c1) << (8u * k1);\n"
"\t\t\t  }\n"
"\t\t\t  g0245d_ud_pv[8 + t1] = v1;\n"
"\t\t\t  if (v1 == 0u) { break; }\n"
"\t\t  }\n"
"\t  }\n"
"\t  g0245d_his(\"v1074 PANIC\");\n"
"\t}\n"
)
patch(DBG, [
    ("panic(const char *str, ...)\n{\n", PANIC_HOOK),
], "v1074: 'pan' marker")

patch(SLEH, [
    ("\t  g0245d_ud_pv[56] = (unsigned int)g0245d_p1_esr;\n",
     "\t  g0245d_ud_pv[56] = (unsigned int)g0245d_p1_esr;\n"
     "\t  { extern void g0245d_his(const char *); g0245d_his(\"v1074 abort\"); }\n"),
], "v1074 abort")

patch(DRV, [
    ("bool NativeUfs8996::start(IOService *provider)\n{\n  ufs8996_step = 1;\n",
     "extern \"C\" unsigned int g0245d_ud_pv[128];\n\n"
     "bool NativeUfs8996::start(IOService *provider)\n{\n"
     "  g0245d_ud_pv[6] = 0x51520005u; /* v1074: ufs start entered */\n"
     "  ufs8996_step = 1;\n"),
    ("bool NativeUfsBlock::start(IOService *provider)\n{\n",
     "bool NativeUfsBlock::start(IOService *provider)\n{\n"
     "  g0245d_ud_pv[6] = 0x51520006u; /* v1074: block start entered */\n"),
    ("        NativeUfsBlock *win = OSTypeAlloc(NativeUfsBlock);\n        if (!win) { continue; }\n",
     "        g0245d_ud_pv[6] = 0x51520001u; /* v1074: win alloc pre */\n"
     "        NativeUfsBlock *win = OSTypeAlloc(NativeUfsBlock);\n"
     "        g0245d_ud_pv[6] = 0x51520002u; /* v1074: win alloc post */\n"
     "        if (!win) { continue; }\n"),
    ("  NativeUfsBlock *device = OSTypeAlloc(NativeUfsBlock);\n  if (!device) { return; }\n",
     "  g0245d_ud_pv[6] = 0x51520003u; /* v1074: dev alloc pre */\n"
     "  NativeUfsBlock *device = OSTypeAlloc(NativeUfsBlock);\n"
     "  g0245d_ud_pv[6] = 0x51520004u; /* v1074: dev alloc post */\n"
     "  if (!device) { return; }\n"),
], "v1074: dev alloc post")
