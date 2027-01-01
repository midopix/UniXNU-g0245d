# -*- coding: utf-8 -*-
# v1090: IOMedia registered (3x, v1089 proof) and one client started per
# media ("G6 startCandidate-ok"), ~19 reads flowed, but no slices/volumes.
# Capture (1) the candidate CLASS NAME at v1081 G5 so we see WHO matched
# each media and WHO failed (the 11-vs-8 delta); (2) what IOKit clients
# actually read through doAsyncReadWrite: first 8 bytes, MBR 0x55AA,
# "EFI PART" @512, "EFI PART" @read-start, first 4 (block,count) requests.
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
    ("rddef",
     '''\t\tg0245d_trace_lit(cls);   /* ring2 stamp with the class name */
\t}
}
''',
     '''\t\tg0245d_trace_lit(cls);   /* ring2 stamp with the class name */
\t}
}
unsigned int g0245d_rdflag;    /* v1090: bit0 MBR 55aa, bit1 EFI PART @512, bit2 EFI PART @read start */
unsigned int g0245d_rdn;       /* v1090: client-read capture count */
unsigned int g0245d_rd0w0;     /* v1090: first 8 bytes of first client read */
unsigned int g0245d_rd0w1;
unsigned int g0245d_rdb[8];    /* v1090: first 4 (block,count) requests */
'''),
], "g0245d_rdflag")

patch(IO, [
    ("candname",
     '''\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
''',
     '''\t\t\t\t\t\t{ const char *g0245d_cand = inst->getMetaClass()->getClassName();
\t\t\t\t\t\t  if (g0245d_cand) { g0245d_trace_lit(g0245d_cand); } }
\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
'''),
], "g0245d_cand = inst->getMetaClass()")

patch(DRV, [
    ("extern",
     '''extern "C" unsigned int g0245d_bsdiag[16];   /* v1088: kext call counters */
''',
     '''extern "C" unsigned int g0245d_bsdiag[16];   /* v1088: kext call counters */
extern "C" unsigned int g0245d_rdflag;  /* v1090 */
extern "C" unsigned int g0245d_rdn;
extern "C" unsigned int g0245d_rd0w0;
extern "C" unsigned int g0245d_rd0w1;
extern "C" unsigned int g0245d_rdb[8];
'''),
    ("helper",
     '''class NativeUfsBlock : public IOBlockStorageDevice {
''',
     '''/* g0245d v1090: capture what IOKit clients actually read through
 * doAsyncReadWrite -- flags for MBR/GPT signatures and the first 8 bytes
 * of the very first client read, so a "media published but scheme sees
 * garbage" situation becomes visible in the 900E window. */
static void ufsblock_rdsig(const uint8_t *p)
{
  volatile const uint8_t *d = g0245d_ufs_data_va;
  if (g0245d_rdn == 0u) {
    g0245d_rd0w0 = ((unsigned)p[0]) | ((unsigned)p[1] << 8) |
                   ((unsigned)p[2] << 16) | ((unsigned)p[3] << 24);
    g0245d_rd0w1 = ((unsigned)p[4]) | ((unsigned)p[5] << 8) |
                   ((unsigned)p[6] << 16) | ((unsigned)p[7] << 24);
  }
  g0245d_rdn++;
  if (d[510] == 0x55u && d[511] == 0xaau) { g0245d_rdflag |= 1u; }
  if (d[512] == 'E' && d[513] == 'F' && d[514] == 'I' && d[515] == ' ' &&
      d[516] == 'P' && d[517] == 'A' && d[518] == 'R' && d[519] == 'T') { g0245d_rdflag |= 2u; }
  if (p[0] == 'E' && p[1] == 'F' && p[2] == 'I' && p[3] == ' ') { g0245d_rdflag |= 4u; }
}

class NativeUfsBlock : public IOBlockStorageDevice {
'''),
    ("firstcalls",
     '''  if (g0245d_bsdiag[11] <= 6u) { g0245d_trace("v1088 U9 awr"); }
''',
     '''  if (g0245d_bsdiag[11] <= 6u) { g0245d_trace("v1088 U9 awr"); }
  if (g0245d_bsdiag[11] <= 4u) {
    g0245d_rdb[(g0245d_bsdiag[11] - 1u) * 2u] = (unsigned int)block;
    g0245d_rdb[(g0245d_bsdiag[11] - 1u) * 2u + 1u] = (unsigned int)count;
  }
'''),
    ("winread",
     '''      if (!ufsblockRead(phys, 1u, g0245d_ufs_data_va)) {
        result = kIOReturnIOError; ufsblock_failures++; break;
      }
''',
     '''      if (!ufsblockRead(phys, 1u, g0245d_ufs_data_va)) {
        result = kIOReturnIOError; ufsblock_failures++; break;
      }
      ufsblock_rdsig(g0245d_ufs_data_va + sub * 512u);
'''),
    ("physread",
     '''      if (!ufsblockRead(lba32, scale, g0245d_ufs_data_va)) {
        result = kIOReturnIOError;
        ufsblock_failures++;
        break;
      }
''',
     '''      if (!ufsblockRead(lba32, scale, g0245d_ufs_data_va)) {
        result = kIOReturnIOError;
        ufsblock_failures++;
        break;
      }
      ufsblock_rdsig(g0245d_ufs_data_va);
'''),
], "ufsblock_rdsig")

print("PATCH1090 DONE")
