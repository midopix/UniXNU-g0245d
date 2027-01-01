# -*- coding: utf-8 -*-
# v1092: IOGUIDPartitionScheme::probe -> scan() fails somewhere.  Header CRC
# already proven OK.  Remaining scan() gates: (a) protective MBR must have a
# 0xEE partition entry, (b) CRC32 of the 128x128 entry array must equal
# hdr_crc_table.  Also the v1091 candidate-name pointers were runtime OSSymbols
# (unresolvable from the kernel image), so copy names into a window-visible
# text ring with result codes: 0 probe-nil, 1 probe-hit, 2 start-enter,
# 3 start-ok, 4 start-fail.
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
    ("pndef",
     '''unsigned int g0245d_gpte[32];    /* v1091: first partition entry, 128B as words */
unsigned int g0245d_gpte_ok;
''',
     '''unsigned int g0245d_gpte[32];    /* v1091: first partition entry, 128B as words */
unsigned int g0245d_gpte_ok;
char         g0245d_pn[16][24];   /* v1092: probe/start candidate names */
unsigned int g0245d_pnr[16];      /* v1092: 0 nil,1 hit,2 start-enter,3 ok,4 fail */
unsigned int g0245d_pn_n;
void
g0245d_pname(const char *cls, unsigned int code)
{
\tunsigned int slot, k;
\tif (cls == 0) { return; }
\tslot = g0245d_pn_n & 15u;
\tfor (k = 0; k < 23u && cls[k] != 0; k++) { g0245d_pn[slot][k] = cls[k]; }
\tg0245d_pn[slot][k] = 0;
\tg0245d_pnr[slot] = code;
\tg0245d_pn_n++;
}
void
g0245d_pname_res(unsigned int code)
{
\tif (g0245d_pn_n == 0u) { return; }
\tg0245d_pnr[(g0245d_pn_n - 1u) & 15u] = code;
}
unsigned int g0245d_ecrc_calc;   /* v1092: CRC32 of entry array as a client read it */
unsigned int g0245d_ecrc_ok;     /* 0 none, 1 match, 2 mismatch */
unsigned int g0245d_mbr[8];      /* v1092: 4 systids + 4 lba_first */
unsigned int g0245d_mbr2[8];     /* v1092: second capture */
unsigned int g0245d_mbr_ok;      /* bit0 cap1, bit1 cap2 */
'''),
], "g0245d_pname")

patch(IO, [
    ("decl",
     '''extern "C" void g0245d_rs_note(const char *cls);
''',
     '''extern "C" void g0245d_rs_note(const char *cls);
extern "C" void g0245d_pname(const char *cls, unsigned int code);
extern "C" void g0245d_pname_res(unsigned int code);
'''),
    ("probe",
     '''\t\t\t\t{ const char *g0245d_pc = inst->getMetaClass()->getClassName();
\t\t\t\t  if (g0245d_pc) { g0245d_trace_lit(g0245d_pc); } }
\t\t\t\tnewInst = inst->probe( this, &score );
\t\t\t\tinst->detach( this );
\t\t\t\tg0245d_trace_lit( newInst ? "v1091 P2 probe-hit" : "v1091 P1 probe-nil" );
''',
     '''\t\t\t\tg0245d_pname(inst->getMetaClass()->getClassName(), 5u);
\t\t\t\tnewInst = inst->probe( this, &score );
\t\t\t\tinst->detach( this );
\t\t\t\tg0245d_pname_res( newInst ? 1u : 0u );
\t\t\t\tg0245d_trace_lit( newInst ? "v1091 P2 probe-hit" : "v1091 P1 probe-nil" );
'''),
    ("g5",
     '''\t\t\t\t\t\t{ const char *g0245d_cand = inst->getMetaClass()->getClassName();
\t\t\t\t\t\t  if (g0245d_cand) { g0245d_trace_lit(g0245d_cand); } }
\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
\t\t\t\t\t\tstarted = startCandidate( inst );
\t\t\t\t\t\tg0245d_trace_lit( started ? "v1081 G6 startCandidate-ok" : "v1081 G6 startCandidate-fail" );
''',
     '''\t\t\t\t\t\tg0245d_pname(inst->getMetaClass()->getClassName(), 2u);
\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
\t\t\t\t\t\tstarted = startCandidate( inst );
\t\t\t\t\t\tg0245d_pname_res( started ? 3u : 4u );
\t\t\t\t\t\tg0245d_trace_lit( started ? "v1081 G6 startCandidate-ok" : "v1081 G6 startCandidate-fail" );
'''),
], "g0245d_pname(inst->getMetaClass()")

patch(DRV, [
    ("extern",
     '''extern "C" unsigned int g0245d_gpte_ok;
''',
     '''extern "C" unsigned int g0245d_gpte_ok;
extern "C" unsigned int g0245d_ecrc_calc;
extern "C" unsigned int g0245d_ecrc_ok;
extern "C" unsigned int g0245d_mbr[8];
extern "C" unsigned int g0245d_mbr2[8];
extern "C" unsigned int g0245d_mbr_ok;
'''),
    ("helpers",
     '''  g0245d_gpte_ok = 1u;
}
''',
     '''  g0245d_gpte_ok = 1u;
}

/* g0245d v1092: zlib-compatible CRC32 (reflected poly 0xEDB88320). */
static unsigned int ufsblock_crc32(unsigned int c, const uint8_t *p, unsigned int n)
{
  unsigned int i, k;
  for (i = 0; i < n; i++) {
    c ^= (unsigned int)p[i];
    for (k = 0; k < 8u; k++) {
      c = (c >> 1) ^ (0xEDB88320u & (0u - (c & 1u)));
    }
  }
  return c;
}

/* g0245d v1092: protective-MBR capture -- the 4 partition entries' systid
 * and lba_first; scan() requires at least one systid==0xEE. */
static void ufsblock_mbrcap(void)
{
  volatile const uint8_t *d = g0245d_ufs_data_va;
  unsigned int *dst;
  unsigned int q, b, w;
  if (d[510] != 0x55u || d[511] != 0xaau) { return; }
  if (!(g0245d_mbr_ok & 1u)) { dst = g0245d_mbr; }
  else if (!(g0245d_mbr_ok & 2u)) { dst = g0245d_mbr2; }
  else { return; }
  for (q = 0; q < 4u; q++) {
    dst[q] = (unsigned int)d[446u + q * 16u + 4u];
    w = 0;
    for (b = 0; b < 4u; b++) { w |= (unsigned int)d[446u + q * 16u + 8u + b] << (8u * b); }
    dst[4u + q] = w;
  }
  if (dst == g0245d_mbr) { g0245d_mbr_ok |= 1u; } else { g0245d_mbr_ok |= 2u; }
}
'''),
    ("winsite",
     '''      ufsblock_rdsig(g0245d_ufs_data_va + sub * 512u);
      ufsblock_gptcap();
      if (sub == 2u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
''',
     '''      ufsblock_rdsig(g0245d_ufs_data_va + sub * 512u);
      ufsblock_gptcap();
      if (sub == 2u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
      if (block == 0u && done == 0u) { ufsblock_mbrcap(); }
      if (block == 2u && count >= 32u) {
        if (done == 0u) { g0245d_ecrc_calc = 0xffffffffu; }
        g0245d_ecrc_calc = ufsblock_crc32(g0245d_ecrc_calc,
            (const uint8_t *)(g0245d_ufs_data_va + sub * 512u), 512u);
        if (done + 1u == count) {
          g0245d_ecrc_calc ^= 0xffffffffu;
          g0245d_ecrc_ok = (g0245d_gpth_ok && g0245d_ecrc_calc == g0245d_gpth[22]) ? 1u : 2u;
        }
      }
'''),
    ("physsite",
     '''      ufsblock_rdsig(g0245d_ufs_data_va);
      ufsblock_gptcap();
      if (lba32 == 0u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
''',
     '''      ufsblock_rdsig(g0245d_ufs_data_va);
      ufsblock_gptcap();
      if (lba32 == 0u && g0245d_gpte_ok == 0u) { ufsblock_gptent(); }
      if (lba32 == 0u) { ufsblock_mbrcap(); }
'''),
], "ufsblock_mbrcap")

print("PATCH1092 DONE")
