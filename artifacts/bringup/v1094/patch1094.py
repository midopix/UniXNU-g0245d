# -*- coding: utf-8 -*-
# v1094: v1093 flashed but no 900E at all -- unknown whether it booted, sliced,
# or crashed.  Add (a) NXSB magic capture on client reads: proves whether the
# window content at partition start is a real APFS container; (b) panic string
# already lands in ud_pv via v1074, parse now prints it; (c) cycle re-reads the
# dump window 60s later to measure liveness (ring growth).
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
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
    ("defs",
     '''unsigned int g0245d_mbr_ok;      /* bit0 cap1, bit1 cap2 */
''',
     '''unsigned int g0245d_mbr_ok;      /* bit0 cap1, bit1 cap2 */
unsigned int g0245d_nxsb;         /* v1094: NXSB magic seen at a client read */
unsigned int g0245d_nxsb_blk;     /* v1094: 512B block number of that read */
unsigned int g0245d_nxsb_hdr[12]; /* v1094: first 48 bytes of the NXSB block */
'''),
], "g0245d_nxsb")

patch(DRV, [
    ("extern",
     '''extern "C" unsigned int g0245d_mbr_ok;
''',
     '''extern "C" unsigned int g0245d_mbr_ok;
extern "C" unsigned int g0245d_nxsb;
extern "C" unsigned int g0245d_nxsb_blk;
extern "C" unsigned int g0245d_nxsb_hdr[12];
'''),
    ("helper",
     '''  if (dst == g0245d_mbr) { g0245d_mbr_ok |= 1u; } else { g0245d_mbr_ok |= 2u; }
}
''',
     '''  if (dst == g0245d_mbr) { g0245d_mbr_ok |= 1u; } else { g0245d_mbr_ok |= 2u; }
}

/* g0245d v1094: NXSB magic capture -- proves the partition content is a real
 * APFS container superblock (first block of the GPT slice). */
static void ufsblock_nxsb(const uint8_t *p, unsigned int blk)
{
  if (p[0] == 0x4eu && p[1] == 0x58u && p[2] == 0x53u && p[3] == 0x42u) {
    unsigned int k, b, v;
    g0245d_nxsb = 1u;
    g0245d_nxsb_blk = blk;
    for (k = 0; k < 12u; k++) {
      v = 0;
      for (b = 0; b < 4u; b++) { v |= ((unsigned int)p[k * 4u + b]) << (8u * b); }
      g0245d_nxsb_hdr[k] = v;
    }
  }
}
'''),
    ("winsite",
     '''      if (block == 0u && done == 0u) { ufsblock_mbrcap(); }
''',
     '''      if (block == 0u && done == 0u) { ufsblock_mbrcap(); }
      ufsblock_nxsb((const uint8_t *)(g0245d_ufs_data_va + sub * 512u), block);
'''),
    ("physsite",
     '''      if (lba32 == 0u) { ufsblock_mbrcap(); }
''',
     '''      if (lba32 == 0u) { ufsblock_mbrcap(); }
      ufsblock_nxsb((const uint8_t *)g0245d_ufs_data_va, lba32);
'''),
], "ufsblock_nxsb")

print("PATCH1094 DONE")
