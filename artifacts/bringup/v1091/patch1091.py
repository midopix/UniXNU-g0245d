# -*- coding: utf-8 -*-
# v1091: the IOMedia nubs get probe-rounds that end without any start
# (G4->G7): candidates are being REJECTED at probe(), right after the
# (0,1)(1,1)(2,32) GPT read sequence.  (a) stamp every probe candidate's
# class name + hit/nil result;  (b) capture the full "EFI PART" header
# (92 B) and the first partition entry (128 B) the way the probing client
# saw them, so the GPT CRCs can be verified offline.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"
DRV = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"

def patch(path, subs, marker):
    src = open(path, "r", encoding="utf-8").read()
    if marker in src:
        print("SKIP", path)
        return
    for tag, old, new in subs:
        c = src.count(old)
        assert c == 1, "anchor %s count=%d" % (tag, c)
        src = src.replace(old, new)
    open(path, "w", encoding="utf-8").write(src)
    print("patched", path)

patch(ARM, [
    ("gptdef",
     '''unsigned int g0245d_rdb[8];    /* v1090: first 4 (block,count) requests */
''',
     '''unsigned int g0245d_rdb[8];    /* v1090: first 4 (block,count) requests */
unsigned int g0245d_gpth[24];    /* v1091: first EFI PART header, 92B as words */
unsigned int g0245d_gpth_ok;
unsigned int g0245d_gpth2[24];   /* v1091: second header capture */
unsigned int g0245d_gpth2_ok;
unsigned int g0245d_gpte[32];    /* v1091: first partition entry, 128B as words */
unsigned int g0245d_gpte_ok;
'''),
], "g0245d_gpth_ok")

patch(IO, [
    ("probename",
     '''\t\t\t\tnewInst = inst->probe( this, &score );
\t\t\t\tinst->detach( this );
\t\t\t\tif (NULL == newInst) {
''',
     '''\t\t\t\t{ const char *g0245d_pc = inst->getMetaClass()->getClassName();
\t\t\t\t  if (g0245d_pc) { g0245d_trace_lit(g0245d_pc); } }
\t\t\t\tnewInst = inst->probe( this, &score );
\t\t\t\tinst->detach( this );
\t\t\t\tg0245d_trace_lit( newInst ? "v1091 P2 probe-hit" : "v1091 P1 probe-nil" );
\t\t\t\tif (NULL == newInst) {
'''),
], "v1091 P2 probe-hit")

patch(DRV, [
    ("extern",
     '''extern "C" unsigned int g0245d_rdb[8];
''',
     '''extern "C" unsigned int g0245d_rdb[8];
extern "C" unsigned int g0245d_gpth[24];
extern "C" unsigned int g0245d_gpth_ok;
extern "C" unsigned int g0245d_gpth2[24];
extern "C" unsigned int g0245d_gpth2_ok;
extern "C" unsigned int g0245d_gpte[32];
extern "C" unsigned int g0245d_gpte_ok;
'''),
    ("helpers",
     '''  if (p[0] == 'E' && p[1] == 'F' && p[2] == 'I' && p[3] == ' ') { g0245d_rdflag |= 4u; }
}
''',
     '''  if (p[0] == 'E' && p[1] == 'F' && p[2] == 'I' && p[3] == ' ') { g0245d_rdflag |= 4u; }
}

/* g0245d v1091: capture the whole GPT header (92 B) once or twice -- the
 * second capture usually belongs to the other media type -- and the first
 * partition entry (128 B, entries area begins 1024 B into the same block).
 * These are what the probing client actually saw; CRCs get verified from
 * the 900E window dump on the host. */
static void ufsblock_gptcap(void)
{
  volatile const uint8_t *d = g0245d_ufs_data_va;
  unsigned int base = 0xffffffffu;
  unsigned int q, b, w;
  unsigned int *dst;
  if (d[512] == 'E' && d[513] == 'F' && d[514] == 'I' && d[515] == ' ') { base = 512u; }
  else if (d[0] == 'E' && d[1] == 'F' && d[2] == 'I' && d[3] == ' ') { base = 0u; }
  if (base == 0xffffffffu) { return; }
  dst = !g0245d_gpth_ok ? g0245d_gpth : (!g0245d_gpth2_ok ? g0245d_gpth2 : 0);
  if (!dst) { return; }
  for (q = 0; q < 23u; q++) {
    w = 0;
    for (b = 0; b < 4u; b++) { w |= (unsigned int)d[base + q * 4u + b] << (8u * b); }
    dst[q] = w;
  }
  if (dst == g0245d_gpth) { g0245d_gpth_ok = 1u; }
  else { g0245d_gpth2_ok = 1u; }
}

static void ufsblock_gptent(void)
{
  volatile const uint8_t *e = g0245d_ufs_data_va + 1024u;
  unsigned int q, b, w;
  if (g0245d_gpte_ok) { return; }
  for (q = 0; q < 32u; q++) {
    w = 0;
    for (b = 0; b < 4u; b++) { w |= (unsigned int)e[q * 4u + b] << (8u * b); }
    g0245d_gpte[q] = w;
  }
  g0245d_gpte_ok = 1u;
}
'''),
    ("winsite",
     '''      ufsblock_rdsig(g0245d_ufs_data_va + sub * 512u);
''',
     '''      ufsblock_rdsig(g0245d_ufs_data_va + sub * 512u);
      ufsblock_gptcap();
      if (sub == 2u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
'''),
    ("physsite",
     '''      ufsblock_rdsig(g0245d_ufs_data_va);
''',
     '''      ufsblock_rdsig(g0245d_ufs_data_va);
      ufsblock_gptcap();
      if (lba32 == 0u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
'''),
], "ufsblock_gptcap")

print("PATCH1091 DONE")
