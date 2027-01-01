import sys
F = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"
a = open(F).read()
if "g0245d_cm_wis" in a:
    print("SKIP v1175 already applied"); sys.exit(0)

DECL = '''extern "C" {
extern volatile uint32_t g0245d_io_rq_n;
extern volatile uint32_t g0245d_cm_wis[16];
extern volatile uint32_t g0245d_cm_wdb[16];
extern volatile uint32_t g0245d_cm_n[16];
}
volatile uint32_t g0245d_cm_wis[16];
volatile uint32_t g0245d_cm_wdb[16];
volatile uint32_t g0245d_cm_n[16];
'''
anc = "static bool ufsblockCommand(const uint8_t *cdb, uint32_t cdb_len, uint32_t bytes,"
assert a.count(anc) == 1, ("def", a.count(anc))
a = a.replace(anc, DECL + anc, 1)

OLD = """  for (w = 0; w < 1000000u; w++) {
    isv = v394Read32(base, Ufs8996::REG_IS);
    if (isv & Ufs8996::IS_UTP_TRANSFER_COMP) {
      complete = true;
      break;
    }
  }
  for (w = 0; w < 200000u; w++) {
    dbv = v394Read32(base, Ufs8996::REG_UTRL_DB);
    if ((dbv & 1u) == 0u) { break; }
  }
"""
assert a.count(OLD) == 1, ("loops", a.count(OLD))
NEW = """  for (w = 0; w < 1000000u; w++) {
    isv = v394Read32(base, Ufs8996::REG_IS);
    if (isv & Ufs8996::IS_UTP_TRANSFER_COMP) {
      complete = true;
      break;
    }
  }
  unsigned int _wis = w;
  for (w = 0; w < 200000u; w++) {
    dbv = v394Read32(base, Ufs8996::REG_UTRL_DB);
    if ((dbv & 1u) == 0u) { break; }
  }
  { unsigned int _c = (g0245d_io_rq_n - 1u) & 15u;
    g0245d_cm_wis[_c] = (unsigned int)_wis;
    g0245d_cm_wdb[_c] = (unsigned int)w;
    g0245d_cm_n[_c]++; }
"""
a = a.replace(OLD, NEW, 1)
open(F, "w").write(a)
print("UFS: applied v1175 poll-count rings")
