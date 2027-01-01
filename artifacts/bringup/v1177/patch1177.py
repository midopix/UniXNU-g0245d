import sys
F = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"
a = open(F).read()
if "g0245d_upm_before" in a:
    print("SKIP v1177 already applied"); sys.exit(0)

# 1) globals
OLD = '''volatile uint32_t g0245d_cmd_tclr[16];
volatile uint32_t g0245d_cmd_tpoll[16];
'''
assert a.count(OLD) == 1, ("glob", a.count(OLD))
NEW = OLD + '''extern "C" {
extern volatile uint32_t g0245d_regmap[64];
extern volatile uint32_t g0245d_pm_before[8];
extern volatile uint32_t g0245d_pm_try[16];
extern volatile uint32_t g0245d_pm_after[8];
extern volatile uint32_t g0245d_pm_bench[16];
extern volatile uint32_t g0245d_pm_bok[16];
extern volatile uint32_t g0245d_pm_log[16];
extern volatile uint32_t g0245d_pm_n;
}
volatile uint32_t g0245d_regmap[64];
volatile uint32_t g0245d_pm_before[8];
volatile uint32_t g0245d_pm_try[16];
volatile uint32_t g0245d_pm_after[8];
volatile uint32_t g0245d_pm_bench[16];
volatile uint32_t g0245d_pm_bok[16];
volatile uint32_t g0245d_pm_log[16];
volatile uint32_t g0245d_pm_n;
'''
a = a.replace(OLD, NEW, 1)

# 2) DME helpers + power-mode change, inserted before the bench function
OLD = '''static void g0245d_ufs_bench(void)
{
'''
assert a.count(OLD) == 1, ("benchdef", a.count(OLD))
HELP = '''static uint32_t g0245d_dme_cmd(uintptr_t b2, unsigned op, uint32_t attr, uint32_t val)
{
  unsigned i;
  uint32_t st;
  for (i = 0u; i < 100000u; i++) {
    if (v394Read32(b2, Ufs8996::REG_HCS) & Ufs8996::HCS_UCRDY) break;
  }
  if (i >= 100000u) return 0xee00u;
  v394Write32(b2, Ufs8996::REG_UICCMDARG1, (attr & 0xffffu) << 16);
  v394Write32(b2, Ufs8996::REG_UICCMDARG2, 0u);
  v394Write32(b2, Ufs8996::REG_UICCMDARG3, (op == 0x02u) ? val : 0u);
  v394Write32(b2, Ufs8996::REG_UICCMD, op);
  for (i = 0u; i < 100000u; i++) {
    if (v394Read32(b2, Ufs8996::REG_IS) & Ufs8996::IS_UCCS) break;
  }
  if (i >= 100000u) return 0xee01u;
  st = v394Read32(b2, Ufs8996::REG_UICCMDARG2) & 0xffu;
  v394Write32(b2, Ufs8996::REG_IS, Ufs8996::IS_UCCS);
  return st;
}
static uint32_t g0245d_dme_get(uintptr_t b2, uint32_t attr)
{
  uint32_t st = g0245d_dme_cmd(b2, 0x01u, attr, 0u);
  if (st != 0u) return 0xffff0000u | st;
  return v394Read32(b2, Ufs8996::REG_UICCMDARG3);
}
static uint32_t g0245d_pm_change(uintptr_t b2, uint32_t gear, uint32_t hs, uint32_t lanes)
{
  uint32_t st;
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1583u, gear);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1580u, lanes);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1584u, 1u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1568u, gear);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1560u, lanes);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x1569u, 1u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x156au, hs);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x15b0u, 8191u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x15b1u, 65535u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0x15b2u, 32767u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0xd041u, 8191u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0xd042u, 65535u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = g0245d_dme_cmd(b2, 0x02u, 0xd043u, 32767u);
  st = g0245d_dme_cmd(b2, 0x02u, 0x1571u, 0x11u);
  g0245d_pm_log[g0245d_pm_n++ & 15u] = st;
  return st;
}

'''
a = a.replace(OLD, HELP + OLD, 1)

# 3) regmap + initial state at bench start
OLD = '''  g0245d_bm_freq = (uint32_t)frq;
  if (lba == 0xffffffffu) { lba = 0u; }
'''
assert a.count(OLD) == 1, ("benchstart", a.count(OLD))
NEW = '''  g0245d_bm_freq = (uint32_t)frq;
  {
    uintptr_t b2 = g0245d_ufs_ctx_base;
    uint32_t i2;
    for (i2 = 0u; i2 < 64u; i2++) { g0245d_regmap[i2] = v394Read32(b2, i2 * 4u); }
    g0245d_pm_before[0] = g0245d_dme_get(b2, 0x1571u);
    g0245d_pm_before[1] = g0245d_dme_get(b2, 0x1568u);
    g0245d_pm_before[2] = g0245d_dme_get(b2, 0x1583u);
    g0245d_pm_before[3] = g0245d_dme_get(b2, 0x156au);
    g0245d_pm_before[4] = g0245d_dme_get(b2, 0x1560u);
    g0245d_pm_before[5] = g0245d_dme_get(b2, 0x1580u);
    g0245d_pm_before[6] = g0245d_dme_get(b2, 0x1561u);
    g0245d_pm_before[7] = g0245d_dme_get(b2, 0x1581u);
  }
  if (lba == 0xffffffffu) { lba = 0u; }
'''
a = a.replace(OLD, NEW, 1)

# 4) gear-change attempts + post bench at the end of the bench body
OLD = '''    g0245d_bm_seq[k] = (uint32_t)((t1 - t0) & 0xffffffffu);
  }
}
'''
assert a.count(OLD) == 1, ("benchend", a.count(OLD))
NEW = '''    g0245d_bm_seq[k] = (uint32_t)((t1 - t0) & 0xffffffffu);
  }

  /* v1177: power-mode change attempts (HS-G3/RateB -> G2/RateA -> G1/RateA) */
  {
    uintptr_t b2 = g0245d_ufs_ctx_base;
    uint32_t l = g0245d_pm_before[6] & 0xfu;
    uint32_t st, rb, okb;
    if (l == 0u) { l = 1u; }
    g0245d_pm_n = 0u;

    st = g0245d_pm_change(b2, 3u, 2u, l);
    rb = g0245d_dme_get(b2, 0x1571u);
    okb = ufsblockRead(lba, 1u, g0245d_ufs_data_va) ? 1u : 0u;
    g0245d_pm_try[0] = st; g0245d_pm_try[1] = rb; g0245d_pm_try[2] = okb;

    if (!(st == 0u && okb == 1u)) {
      st = g0245d_pm_change(b2, 2u, 1u, l);
      rb = g0245d_dme_get(b2, 0x1571u);
      okb = ufsblockRead(lba, 1u, g0245d_ufs_data_va) ? 1u : 0u;
      g0245d_pm_try[3] = st; g0245d_pm_try[4] = rb; g0245d_pm_try[5] = okb;
    }
    if (!(st == 0u && okb == 1u)) {
      st = g0245d_pm_change(b2, 1u, 1u, l);
      rb = g0245d_dme_get(b2, 0x1571u);
      okb = ufsblockRead(lba, 1u, g0245d_ufs_data_va) ? 1u : 0u;
      g0245d_pm_try[6] = st; g0245d_pm_try[7] = rb; g0245d_pm_try[8] = okb;
    }

    g0245d_pm_after[0] = g0245d_dme_get(b2, 0x1571u);
    g0245d_pm_after[1] = g0245d_dme_get(b2, 0x1568u);
    g0245d_pm_after[2] = g0245d_dme_get(b2, 0x1583u);
    g0245d_pm_after[3] = g0245d_dme_get(b2, 0x156au);
    g0245d_pm_after[4] = g0245d_dme_get(b2, 0x1560u);
    g0245d_pm_after[5] = g0245d_dme_get(b2, 0x1580u);
    for (uint32_t k = 0u; k < 16u; k++) {
      uint64_t t0 = g0245d_cntvct();
      bool ok2 = ufsblockRead(lba, 1u, g0245d_ufs_data_va);
      uint64_t t1 = g0245d_cntvct();
      g0245d_pm_bench[k] = (uint32_t)((t1 - t0) & 0xffffffffu);
      g0245d_pm_bok[k] = ok2 ? 1u : 0u;
    }
  }
}
'''
a = a.replace(OLD, NEW, 1)

open(F, "w").write(a)
print("UFS: applied v1177 pm state + HS gear-change attempts")
