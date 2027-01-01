import sys
F = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"
a = open(F).read()
if "g0245d_bm_tag" in a:
    print("SKIP v1176 already applied"); sys.exit(0)

# 1) extend the v1175 globals block + timing helper
OLD_DECL = '''extern "C" {
extern volatile uint32_t g0245d_io_rq_n;
extern volatile uint32_t g0245d_cm_wis[16];
extern volatile uint32_t g0245d_cm_wdb[16];
extern volatile uint32_t g0245d_cm_n[16];
}
volatile uint32_t g0245d_cm_wis[16];
volatile uint32_t g0245d_cm_wdb[16];
volatile uint32_t g0245d_cm_n[16];
'''
NEW_DECL = OLD_DECL + '''extern "C" {
extern volatile uint32_t g0245d_bm_tag[32];
extern volatile uint32_t g0245d_bm_a[32];
extern volatile uint32_t g0245d_bm_b[32];
extern volatile uint32_t g0245d_bm_seq[16];
extern volatile uint32_t g0245d_bm_freq;
extern volatile uint32_t g0245d_bm_cnt;
extern volatile uint32_t g0245d_cmd_ti;
extern volatile uint32_t g0245d_cmd_tclr[16];
extern volatile uint32_t g0245d_cmd_tpoll[16];
}
volatile uint32_t g0245d_bm_tag[32];
volatile uint32_t g0245d_bm_a[32];
volatile uint32_t g0245d_bm_b[32];
volatile uint32_t g0245d_bm_seq[16];
volatile uint32_t g0245d_bm_freq;
volatile uint32_t g0245d_bm_cnt;
volatile uint32_t g0245d_cmd_ti;
volatile uint32_t g0245d_cmd_tclr[16];
volatile uint32_t g0245d_cmd_tpoll[16];
static inline uint64_t g0245d_cntvct(void) {
  uint64_t v;
  __asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(v));
  return v;
}
'''
assert a.count(OLD_DECL) == 1, ("decl", a.count(OLD_DECL))
a = a.replace(OLD_DECL, NEW_DECL, 1)

# 2) t-clear start (before the descriptor clear loop)
OLD = '''const uint64_t data_phys = ufsblock_data_phys();

  for (w = 0; w < 4096u; w++) { utrd[w] = 0; ucd[w] = 0; }
'''
assert a.count(OLD) == 1, ("clear", a.count(OLD))
NEW = '''const uint64_t data_phys = ufsblock_data_phys();

  uint64_t _tc0 = g0245d_cntvct();
  for (w = 0; w < 4096u; w++) { utrd[w] = 0; ucd[w] = 0; }
'''
a = a.replace(OLD, NEW, 1)

# 3) doorbell timestamp
OLD = '''  if (isWrite) { __asm__ volatile("dsb sy" ::: "memory"); }
  v394Write32(base, Ufs8996::REG_UTRL_RUN, 1u);
  v394Write32(base, Ufs8996::REG_UTRL_DB, 1u);
'''
assert a.count(OLD) == 1, ("door", a.count(OLD))
NEW = '''  if (isWrite) { __asm__ volatile("dsb sy" ::: "memory"); }
  v394Write32(base, Ufs8996::REG_UTRL_RUN, 1u);
  uint64_t _td0 = g0245d_cntvct();
  v394Write32(base, Ufs8996::REG_UTRL_DB, 1u);
'''
a = a.replace(OLD, NEW, 1)

# 4) per-command timing ring, appended after the v1175 slot recorder
OLD = '''  { unsigned int _c = (g0245d_io_rq_n - 1u) & 15u;
    g0245d_cm_wis[_c] = (unsigned int)_wis;
    g0245d_cm_wdb[_c] = (unsigned int)w;
    g0245d_cm_n[_c]++; }
'''
assert a.count(OLD) == 1, ("cmn", a.count(OLD))
NEW = OLD + '''  { uint32_t _ri = (g0245d_cmd_ti++) & 15u;
    g0245d_cmd_tclr[_ri] = (uint32_t)(_td0 - _tc0);
    g0245d_cmd_tpoll[_ri] = (uint32_t)(g0245d_cntvct() - _td0); }
'''
a = a.replace(OLD, NEW, 1)

# 5) boot-time bench: 32x same LBA + 16x sequential, timed with cntvct
OLD = '''static void g0245dUfsPublishBlock(IOService *owner)
{
'''
assert a.count(OLD) == 1, ("pubdef", a.count(OLD))
BENCH = '''static void g0245d_ufs_bench(void)
{
  uint32_t lba = ufs8996_ud_lba;
  uint64_t frq;
  __asm__ volatile("mrs %0, cntfrq_el0" : "=r"(frq));
  g0245d_bm_freq = (uint32_t)frq;
  if (lba == 0xffffffffu) { lba = 0u; }
  for (uint32_t k = 0u; k < 32u; k++) {
    uint64_t t0 = g0245d_cntvct();
    bool ok = ufsblockRead(lba, 1u, g0245d_ufs_data_va);
    uint64_t t1 = g0245d_cntvct();
    g0245d_bm_tag[k] = k;
    g0245d_bm_a[k] = (uint32_t)((t1 - t0) & 0xffffffffu);
    g0245d_bm_b[k] = ok ? 1u : 0u;
    g0245d_bm_cnt++;
  }
  for (uint32_t k = 0u; k < 16u; k++) {
    uint64_t t0 = g0245d_cntvct();
    (void)ufsblockRead(lba + 1u + k, 1u, g0245d_ufs_data_va);
    uint64_t t1 = g0245d_cntvct();
    g0245d_bm_seq[k] = (uint32_t)((t1 - t0) & 0xffffffffu);
  }
}

'''
a = a.replace(OLD, BENCH + OLD, 1)

# 6) call the bench once, right after capacity is cached
OLD = '''  ufsblock_blocks = blocks;
'''
assert a.count(OLD) == 1, ("blocks", a.count(OLD))
NEW = '''  ufsblock_blocks = blocks;

  { static bool _bm = false;
    if (!_bm) { _bm = true; g0245d_ufs_bench(); } }
'''
a = a.replace(OLD, NEW, 1)

open(F, "w").write(a)
print("UFS: applied v1176 cntvct timing probe + boot bench")
