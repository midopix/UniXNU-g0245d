import sys
F = "$HOME/g0245d-local/drivers/NativeUfs8996/NativeUfs8996.cpp"
a = open(F).read()
if "g0245d_io_rq_lba" in a:
    print("SKIP v1174 already applied"); sys.exit(0)
anc = "  g0245d_bsdiag[11]++;\n"
assert a.count(anc) == 1, ("awr anchor", a.count(anc))
DECL = 'extern "C" {\nextern volatile uint32_t g0245d_io_rq_lba[16];\nextern volatile uint32_t g0245d_io_rq_cnt[16];\nextern volatile uint32_t g0245d_io_rq_tick[16];\nextern volatile uint32_t g0245d_io_rq_lr[16];\nextern volatile uint32_t g0245d_io_rq_n;\n}\nvolatile uint32_t g0245d_io_rq_lba[16];\nvolatile uint32_t g0245d_io_rq_cnt[16];\nvolatile uint32_t g0245d_io_rq_tick[16];\nvolatile uint32_t g0245d_io_rq_lr[16];\nvolatile uint32_t g0245d_io_rq_n;\n\n'
BODY = '  { extern unsigned int g0245d_tick_raw;\n    unsigned int _rq = g0245d_io_rq_n & 15u;\n    g0245d_io_rq_lba[_rq] = (uint32_t)block;\n    g0245d_io_rq_cnt[_rq] = (uint32_t)count;\n    g0245d_io_rq_tick[_rq] = g0245d_tick_raw;\n    g0245d_io_rq_lr[_rq] = (uint32_t)(unsigned long)__builtin_return_address(0);\n    g0245d_io_rq_n++; }\n'
a = a.replace(anc, anc + BODY, 1)
anc2 = "IOReturn NativeUfsBlock::doAsyncReadWrite(IOMemoryDescriptor *buffer, UInt64 block,"
assert a.count(anc2) == 1, ("def anchor", a.count(anc2))
a = a.replace(anc2, DECL + anc2, 1)
open(F, "w").write(a)
print("UFS: applied v1174 io request ring")
