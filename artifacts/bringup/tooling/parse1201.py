# -*- coding: utf-8 -*-
import struct, bisect
TMP = r"<win-home>\UniWork\<session>\UniWorkSpace\IM\.tmp"
win = open(TMP + r"\vals-v1201-win.bin","rb").read(); WINVA = None
syms = {}; symlist = []
for ln in open(TMP + r"\nm1201.txt", encoding="utf-8", errors="replace"):
    pp = ln.split()
    if len(pp) >= 3:
        try:
            a = int(pp[0],16) & 0xffffffff; syms[pp[2]] = a; symlist.append((a, pp[2]))
        except: pass
symlist.sort(); ks = [a for a,_ in symlist]
# v1174: auto-detect window base from the self-pointer in _g0245d_run_kbase
_nmk = syms.get("_g0245d_run_kpc8")
_j = win.find(struct.pack("<Q", 0xfffffff000000000 | _nmk)) if _nmk else -1
if _j < 0:
    raise SystemExit("WINVA autodetect failed")
WINVA = syms["_g0245d_run_kbase"] - _j
print("WINVA(autodetect)=0x%08x" % WINVA)
WIN2VA = 0x07b58000  # VA corresponding to win2Hex a3158000
def sname(va):
    if va == 0: return "-"
    i = bisect.bisect_right(ks, va)
    return "?" if i == 0 else "%s+0x%x" % (symlist[i-1][1], va - symlist[i-1][0])
def w(n):
    a = syms.get(n)
    if a is None: return None
    off = a - WINVA
    return struct.unpack_from("<I", win, off)[0] if 0 <= off <= len(win)-4 else None
def w64(n):
    a = syms.get(n) - WINVA
    lo, hi = struct.unpack_from("<II", win, a)
    return (hi << 32) | lo
def vec(n, cnt):
    a = syms[n] - WINVA
    return [struct.unpack_from("<I", win, a+4*i)[0] for i in range(cnt)]
def vec64(n, cnt):
    a = syms[n] - WINVA
    return [struct.unpack_from("<Q", win, a+8*i)[0] for i in range(cnt)]
def hexs(v): return "0x%x" % v if v is not None else "None"

print("== v1174: who runs at the dump ==")
print("dump_ran=%s cur_thr=0x%016x cur_task=0x%016x" % (
    w("_g0245d_dump_ran"), w64("_g0245d_dump_curthr64") or 0,
    w64("_g0245d_dump_curtask64") or 0))
print("cur_state=%s cur_wres=%s cur_upc=%s(%s)" % (
    w("_g0245d_dump_cur_state"), w("_g0245d_dump_cur_wres"),
    hexs(w("_g0245d_dump_cur_upc")), sname(w("_g0245d_dump_cur_upc") or 0)))
print()
print("== captured new thread (nthr) ==")
nt = w64("_g0245d_p1_nthr64") or 0
print("nthr64=0x%016x nthr_task=0x%016x (ntask=0x%016x) nth_ok=%s" % (
    nt, w64("_g0245d_nthr_task64") or 0, w64("_g0245d_p1_ntask64") or 0,
    w("_g0245d_nth_ok")))
raw = vec("_g0245d_nth_raw", 16)
print("nth_raw:", " ".join("%08x" % x for x in raw))
print()
print("== svc ring with threads (index = svc order) ==")
rn = w("_g0245d_svc_ring_n") or 0
ring = vec64("_g0245d_svc_ring", 8) if "_g0245d_svc_ring" in syms else None
thr = vec64("_g0245d_lsvc_thr", 8)
tick = vec("_g0245d_lsvc_tick", 8)
print("svc_ring_n=%s" % rn)
for i in range(8):
    j = (rn - 8 + i) & 7 if rn >= 8 else i
    print("  no=%s thr=0x%016x tick=%s" % (ring[j] if ring else "?", thr[j], tick[j]))
print()
print("== vm_fault ring (last 4) ==")
vn = w("_g0245d_vf_n") or 0
vt = vec64("_g0245d_vf_thr4", 4); vk = vec("_g0245d_vf_tick4", 4); vva = vec64("_g0245d_vf_va4", 4)
print("vf_n=%s" % vn)
for i in range(4):
    j = (vn - 4 + i) & 3 if vn >= 4 else i
    print("  thr=0x%016x tick=%s va=0x%x" % (vt[j], vk[j], vva[j]))
print()
print("== thread_terminate ring (thread ptrs) ==")
tn = w("_g0245d_ttrm_n") or 0
rth = vec("_g0245d_ttrm_rth", 4)
print("ttrm_n=%s last thread lo=%s ring=[%s]" % (tn, hexs(w("_g0245d_ttrm_tlo")),
    " ".join(hex(x) for x in rth)))

print()
print("== per-tick interrupted-thread ring (v1172: +task/state/cont) ==")
rni = w("_g0245d_run_i") or 0
rt4 = vec64("_g0245d_run_thr4", 4); rk4 = vec("_g0245d_run_k4", 4)
rtk4 = vec64("_g0245d_run_task4", 4)
rst4 = vec("_g0245d_run_state4", 4); rct4 = vec("_g0245d_run_cont4", 4)
rupc = vec64("_g0245d_run_upc4", 4); rux0 = vec("_g0245d_run_ux04", 4)
print("run_i=%s" % rni)
for i in range(4):
    j = (rni - 4 + i) & 3 if rni >= 4 else i
    print("  thr=0x%016x task=0x%016x state=%s cont=0x%x tick=%s upc=0x%x x0=0x%x" % (rt4[j], rtk4[j], rst4[j], rct4[j], rk4[j], rupc[j], rux0[j]))
print()
print()
print("== baseline ==")
print("msx: n=%s err=%s call=%s tick=%s" % (w("_g0245d_msx_n"), w("_g0245d_msx_err"),
    w("_g0245d_msx_call"), w("_g0245d_msx_k")))
print("p1tc=%s p1th_n=%s hb2=%s tick_raw=%s" % (w("_g0245d_p1tc"),
    w("_g0245d_p1th_n"), w("_g0245d_hb2"), w("_g0245d_tick_raw")))
print("phase=%s chg_code=%s chg_tick=%s fault_pid1=%s" % (hexs(w("_g0245d_pid1_phase")),
    w("_g0245d_p1_chg_code"), w("_g0245d_p1_chg_tick"), w("_g0245d_fault_pid1")))
print("mtrap ring=%s svc_last=%s" % (
    [struct.unpack_from("<Q", win, syms["_g0245d_mtrap_ring"]-WINVA+8*i)[0] for i in range(8)],
    hexs(w("_g0245d_svc_last_no"))))
print()
print("== v1172 attribution ==")
kt = w64("_g0245d_ktask64") or 0
nt = w64("_g0245d_p1_ntask64") or 0
ct = w64("_g0245d_dump_curtask64") or 0
print("kernel_task=0x%016x ntask(launchd)=0x%016x cur_task=0x%016x" % (kt, nt, ct))
print("cur_task == kernel_task ? %s" % (ct == kt and ct != 0))
print("cur_task == ntask ? %s" % (ct == nt and ct != 0))
print()
print("== v1172 launchd thread (nthr re-enabled) ==")
print("nthr64=0x%016x nthr_task=0x%016x nth_ok=%s" % (
    w64("_g0245d_p1_nthr64") or 0, w64("_g0245d_nthr_task64") or 0, w("_g0245d_nth_ok")))
print("state=%s pri=%s wres=%s wev=0x%x cont=0x%x upc=0x%x" % (
    w("_g0245d_nth_state"), w("_g0245d_nth_pri"), w("_g0245d_nth_wres"),
    (w("_g0245d_nth_wev") or 0), (w("_g0245d_nth_cont") or 0), (w("_g0245d_nth_upc") or 0)))
print("nth_raw:", " ".join("%08x" % x for x in vec("_g0245d_nth_raw", 16)))
print()

print()

print("== v1174: gate ops ring ==")
g0 = w64("_g0245d_nth_gate64") or 0
opn = {1:"try_close",2:"close",3:"open",4:"handoff",5:"steal",6:"mtx_gate_wait",7:"gate_init"}
gi = w("_g0245d_ga_i") or 0
gn = w("_g0245d_ga_n") or 0
gs = vec64("_g0245d_ga_gate", 64); th = vec64("_g0245d_ga_thr", 64)
lr = vec("_g0245d_ga_lr", 64); tk = vec("_g0245d_ga_tick", 64); op = vec("_g0245d_ga_op", 64)
print("ga_n=%d ga_i=%d launchd_gate=0x%016x" % (gn, gi, g0))
start = max(0, gi - 64)
for k in range(start, gi):
    p = k & 63
    tag = " <<< LAUNCHD GATE" if gs[p] == g0 else ""
    ag = vec64("_g0245d_ga_arg", 64)
    print("  [%d] %s gate=0x%016x thr=0x%016x lr=0x%08x(%s) tick=%d arg=0x%016x%s" % (
        k, opn.get(op[p], "?"), gs[p], th[p], lr[p], sname(lr[p]), tk[p], ag[p], tag))
print()

print("== v1174: launchd lock ptr/word + gate 16-word neighbourhood ==")
print("nth_lock64=0x%016x lockw0=0x%08x" % (w64("_g0245d_nth_lock64") or 0, w("_g0245d_nth_lockw0") or 0))
ar = vec64("_g0245d_nth_around", 16)
g0 = w64("_g0245d_nth_gate64") or 0
for i in range(16):
    va = (g0 - 0x40 + 8*i) & 0xffffffffffffffff
    mark = "  << gate.gt_data" if i == 8 else ("  << gate.gt_turnstile" if i == 9 else ("  << gate.gt_flags" if i == 10 else ""))
    print("  [%+d] %016x: %016x%s" % (i-8, va, ar[i], mark))
print()
print("== v1174: launchd thread blocking site + gate_wait backtrace ==")
bcon = w64("_g0245d_nth_blk_con") or 0
blr = w("_g0245d_nth_blk_lr") or 0
print("nth_blk : n=%s con=0x%016x lr=0x%x(%s) tick=%s" % (
    w("_g0245d_nth_blk_n"), bcon, blr, sname(blr), w("_g0245d_nth_blk_tick")))
g64 = w64("_g0245d_nth_gate64") or 0
gw = vec64("_g0245d_nth_gate_w", 3) if "_g0245d_nth_gate_w" in syms else [0,0,0]
print("gate=0x%016x data=0x%016x ts=0x%016x flags=0x%08x" % (g64, gw[0], gw[1], gw[2] & 0xffffffff))
nbn = w("_g0245d_nth_bt_n") or 0
print("bt_n=%d tick=%s" % (nbn, w("_g0245d_nth_bt_tick")))
_r1 = w64("_g0245d_nth_ret1") or 0
ht = w64("_g0245d_nth_hold_task64") or 0
print("holder: raw=0x%016x ok=%s state=%s pri=%s wres=%s wev=0x%016x cont=0x%016x upc=0x%016x task=0x%016x" % (
    w64("_g0245d_nth_hold64") or 0, w("_g0245d_nth_hold_ok"), w("_g0245d_nth_hold_state"),
    w("_g0245d_nth_hold_pri"), w("_g0245d_nth_hold_wres"),
    w64("_g0245d_nth_hold_wev64") or 0, w64("_g0245d_nth_hold_cont64") or 0,
    w64("_g0245d_nth_hold_upc64") or 0, ht))
for _nm,_v in (("kernel_task", w64("_g0245d_ktask64") or 0), ("launchd ntask", w64("_g0245d_p1_ntask64") or 0), ("holder", ht)):
    print("  %s = 0x%016x" % (_nm,_v))
print("  holder==kernel_task ? %s ; holder==ntask ? %s" % (ht==(w64("_g0245d_ktask64") or 0) and ht!=0, ht==(w64("_g0245d_p1_ntask64") or 0) and ht!=0))
print("fp1=0x%016x ret1=0x%08x(%s)" % (w64("_g0245d_nth_fp1") or 0, _r1 & 0xffffffff, sname(_r1 & 0xffffffff)))
bt = vec64("_g0245d_nth_bt", 12)
for i in range(min(nbn, 12)):
    print("  bt[%02d] 0x%08x %s" % (i, bt[i] & 0xffffffff, sname(bt[i] & 0xffffffff)))
print()

print()
print("== v1174: dead-gate rescue ==")
print("rescue_n=%s msgate=0x%016x holder=0x%016x" % (
    w("_g0245d_gw_rescue_n"), w64("_g0245d_gw_rescue_g") or 0, w64("_g0245d_gw_rescue_h") or 0))

print()
print("== v1174: panic msg ==")
pm = None
_pp = syms.get("_g0245d_pmsg")
if _pp is not None:
    _o = _pp - WINVA
    pm = win[_o:_o+160].split(b"\x00")[0]
print("pmsg_ok=%s caller=0x%016x(%s)" % (
    w("_g0245d_pmsg_ok"), w64("_g0245d_pcaller64") or 0, sname(w64("_g0245d_pcaller64") or 0)))
print("MSG:", pm)

print()
print("== v1174: full dyld desc ==")
_d = syms.get("_g0245d_dyld_desc")
if _d is not None and WINVA <= _d < WINVA + len(win):
    o = _d - WINVA
    print(win[o:o+512].split(b"\x00")[0].decode("utf-8", "replace"))
else:
    print("not in window:", _d)

print()
print("== v1174: mockfs lookup counts [sbin/dev/dyld/probe/libsys/libobjc/launchd/enoent] ==")
_a = syms.get("_g0245d_mock_lk")
if _a is not None and WINVA <= _a < WINVA + len(win):
    _o = _a - WINVA
    print([struct.unpack_from("<I", win, _o + 4*i)[0] for i in range(8)])
else:
    print("mock_lk not in window:", _a)

print()
print("== v1174: rootfs name ==")
try:
    rf = open(TMP + r"\vals-v1172-rfs.bin", "rb").read()
    print(rf.split(b"\x00")[0])
except Exception as e:
    print("no rfs:", e)

print()
print("== v1174: /dev/disk nodes ==")
_d = syms.get("_g0245d_diskhit"); _e = syms.get("_g0245d_devhit")
if _d and WINVA <= _d < WINVA+len(win):
    dh = win[_d-WINVA:_d-WINVA+8]; eh = win[_e-WINVA:_e-WINVA+32]
    print("diskN:", [f"disk{i}" for i in range(8) if dh[i]])
    print("diskNsM:", [f"disk{i}s{j+1}" for i in range(8) for j in range(4) if eh[i*4+j]])
else:
    print("not in window", _d, _e)

print()
print("== v1174: SystemOS mount ==")
_s = syms.get("_g0245d_sysos")
if _s and WINVA <= _s < WINVA+len(win)-96:
    so = struct.unpack_from("<24i", win, _s-WINVA)
    lbl = ["[0]ok","[1]rootdev","[2]dev(d0s1)","[3]dev(d1s1)","[4]pick","[5]copyout",
           "[6]mnt rc(preboot)","[7]mnt rc(cry)","[8]cache(preboot)","[9]cache(cry)",
           "[10]env","[11]umnt(preboot)","[12]umnt(cry)"]
    for i,l in enumerate(lbl): print(l, "=", so[i])
else:
    print("sysos not in window", _s)

print()
print("== v1174: PID1 open/openat ring ==")
_on = w("_g0245d_op_n")
_ocode = syms.get("_g0245d_op_code"); _odir = syms.get("_g0245d_op_dir"); _opath = syms.get("_g0245d_op_path")
print("op_n =", _on)
if _on is not None and _ocode is not None:
    names = {5:"open", 277:"open_ext", 398:"open_nc", 463:"openat", 464:"openat_nc", 92:"fcntl", 406:"fcntl_nc", 153:"pread", 414:"pread_nc", 197:"mmap", 339:"fstat64", 6:"close", 399:"close_nc", 294:"sr_check", 536:"sr_map2"}
    lim = min(_on, 32)
    start = (_on - 32) if _on >= 32 else 0
    for k in range(lim):
        i = (start + k) % 32
        c = struct.unpack_from("<I", win, _ocode - WINVA + 4*i)[0]
        d = struct.unpack_from("<I", win, _odir - WINVA + 4*i)[0]
        s = win[_opath - WINVA + 64*i: _opath - WINVA + 64*i + 64].split(b"\0")[0]
        extra = ""
        if c in (92, 406):
            a1 = struct.unpack_from("<I", win, syms["_g0245d_op_a1"] - WINVA + 4*i)[0]
            extra = " cmd=%d(0x%x)" % (a1, a1)
        elif c in (153, 414):
            a2 = struct.unpack_from("<I", win, syms["_g0245d_op_a2"] - WINVA + 4*i)[0]
            a3 = struct.unpack_from("<I", win, syms["_g0245d_op_a3"] - WINVA + 4*i)[0]
            extra = " fd=%d size=%d off=%d" % (d, a2, a3)
        elif c == 197:
            a1 = struct.unpack_from("<I", win, syms["_g0245d_op_a1"] - WINVA + 4*i)[0]
            a2 = struct.unpack_from("<I", win, syms["_g0245d_op_a2"] - WINVA + 4*i)[0]
            a3 = struct.unpack_from("<I", win, syms["_g0245d_op_a3"] - WINVA + 4*i)[0]
            a4 = struct.unpack_from("<I", win, syms["_g0245d_op_a4"] - WINVA + 4*i)[0]
            a5 = struct.unpack_from("<I", win, syms["_g0245d_op_a5"] - WINVA + 4*i)[0]
            extra = " addr=0x%x len=0x%x prot=0x%x flags=0x%x fd=%d off=0x%x" % (d, a1, a2, a3, a4, a5)
        elif c in (339, 6, 399):
            extra = " fd=%d" % d
        elif c == 294:
            extra = " a0=0x%x a1=0x%x" % (d, struct.unpack_from("<I", win, syms["_g0245d_op_a1"] - WINVA + 4*i)[0])
        print("  #%02d %s a0=0x%x path=%s%s" % ((start + k), names.get(c, str(c)),
              d, s.decode("utf-8", "replace"), extra))

print()
print("== v1174: shared-region syscall probe ==")
_sr = syms.get("_g0245d_sr")
if _sr and WINVA <= _sr < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _sr-WINVA)
    print("map2 call n=%d files=%d mappings=%d kr=%d slide=0x%x | check_np n=%d has_reg=%d | stage=%d" % (
        v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]))
else:
    print("sr not in window", _sr)

print()
print("== v1174: F_ADDFILESIGS probe (sig[8]) ==")
_sg = syms.get("_g0245d_sig")
if _sg and WINVA <= _sg < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _sg-WINVA)
    print("cnt=%d cmd=%d blob_size=%d blob_hit=%d add_err=%d cpy_err=%d endpg=%d stage=%d" % tuple(v))
else:
    print("sig not in window", _sg)

print()
print("== v1174: return ring (code err rval) ==")
rn_ = w("_g0245d_rn") or 0
names2 = {5:"open", 277:"open_ext", 398:"open_nc", 463:"openat", 464:"openat_nc", 92:"fcntl", 406:"fcntl_nc", 153:"pread", 414:"pread_nc", 197:"mmap", 339:"fstat64", 6:"close", 399:"close_nc", 294:"sr_check", 536:"sr_map2"}
print("rn =", rn_)
if "_g0245d_rcode" in syms and rn_:
    lim = min(rn_, 36); start = (rn_ - 36) if rn_ >= 36 else 0
    for k in range(lim):
        i = (start + k) % 32
        c = struct.unpack_from("<I", win, syms["_g0245d_rcode"] - WINVA + 4*i)[0]
        e = struct.unpack_from("<i", win, syms["_g0245d_rerr"] - WINVA + 4*i)[0]
        v = struct.unpack_from("<q", win, syms["_g0245d_rval"] - WINVA + 8*i)[0]
        print("  #%02d %s err=%d rval=0x%x (%d)" % (start+k, names2.get(c, str(c)), e, v & 0xffffffffffffffff, v))
fc = syms.get("_g0245d_sigfc")
if fc and WINVA <= fc < WINVA+len(win)-16:
    v = struct.unpack_from("<4i", win, fc-WINVA)
    print("fcntl@kern: cnt=%d cmd=%d fd=%d" % (v[0], v[1], v[2]))


print()
print("== v1174: close-vault (vault[8]) ==")
_v = syms.get("_g0245d_vault")
if _v and WINVA <= _v < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _v-WINVA)
    print("want=%d dirfd=%d hits=%d openerr=%d okn=%d lastfd=%d seenn=%d" % tuple(v[:7]))
else:
    print("vault not in window", _v)


print()
print("== v1174: vnode probe (vnprobe[8]) ==")
_vn = syms.get("_g0245d_vnprobe")
if _vn and WINVA <= _vn < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _vn-WINVA)
    print("lookup dir: v_type=%d v_tag=%d vp=0x%x | open1at dvp: v_type=%d v_tag=%d vp=0x%x rescues=%d open1err=%d" % (
        v[0], v[6], v[1] & 0xffffffff, v[2], v[4], v[3] & 0xffffffff, v[5], v[7]))
else:
    print("vnprobe not in window", _vn)


print()
print("== v1174: cs_blob_add step errors (csb[16]) ==")
_c = syms.get("_g0245d_csb")
if _c and WINVA <= _c < WINVA+len(win)-64:
    v = struct.unpack_from("<16i", win, _c-WINVA)
    names = ["init_validated", "reconstitute1", "reg_monitor", "mac_vnode_check_sig",
             "cs_flags_after", "signer_type", "verify_monitor", "reconstitute2",
             "multilevel_hash", "aux_blobs", "accel_entit", "force_ok_errno"]
    for i, n in enumerate(names):
        print("  [%d] %s = %d" % (i, n, v[i]))
    print("  flags(arg)=%d platform(arg)=%d blobsize(arg)=%d" % (v[12], v[13], v[14]))
else:
    print("csb not in window", _c)


print()
print("== v1174: shared-region map details (srm[8]) ==")
_m = syms.get("_g0245d_srm")
if _m and WINVA <= _m < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _m-WINVA)
    print("setup_err=%d rdir_vp=0x%x sr_vnode=0x%x rootvnode=0x%x" % (v[0], v[1] & 0xffffffff, v[2] & 0xffffffff, v[3] & 0xffffffff))
    print("map_file kr=%d | setup kr=%d | slide kr=%d idx=%d" % (v[4], v[5], v[6], v[7]))
else:
    print("srm not in window", _m)


print()
print("== v1174: setup loop probe (srf[8]) ==")
_sf = syms.get("_g0245d_srf")
if _sf and WINVA <= _sf < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _sf-WINVA)
    print("last fd=%d fg_flag=0x%x processed=%d | FREAD_bypass=%d | mac_err=%d mac_bypass=%d | v_type=%d" % (
        v[1], v[2], v[3], v[4], v[5], v[6], v[7]))
else:
    print("srf not in window", _sf)


print()
print("== v1174: setup tail probe (srg[8]) ==")
_sg = syms.get("_g0245d_srg")
if _sg and WINVA <= _sg < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _sg-WINVA)
    print("stage=%d idx=%d off=0x%x size=0x%x | cs_enforce=%d | file_control=0x%x | fsize=0x%x | files_ok=%d" % (
        v[0], v[1], v[2] & 0xffffffff, v[3] & 0xffffffff, v[4], v[5] & 0xffffffff, v[6] & 0xffffffff, v[7]))
else:
    print("srg not in window", _sg)


print()
print("== v1174: PID1 syscall census (p1[8]/p1n[16]) ==")
_p1 = syms.get("_g0245d_p1")
_p1n = syms.get("_g0245d_p1n")
if _p1 and WINVA <= _p1 < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _p1-WINVA)
    print("total=%d  post_map2=%d  map2_seen=%d  map2_kr=%d  map2_calls=%d" % (
        v[0], v[1], v[2], v[4], v[5]))
    if _p1n and WINVA <= _p1n < WINVA+len(win)-64:
        rr = struct.unpack_from("<16i", win, _p1n-WINVA)
        start = (v[3] - 16) % 16
        out = []
        for k in range(16):
            out.append(rr[(v[3] - 16 + k) % 16])
        print("last16 syscalls:", " ".join(str(x) for x in out))
else:
    print("p1 not in window", _p1)


print()
print("== v1174: high syscall args (p1a[8]) ==")
_pa = syms.get("_g0245d_p1a")
if _pa and WINVA <= _pa < WINVA+len(win)-32:
    v = struct.unpack_from("<8i", win, _pa-WINVA)
    print("code=%d pc=0x%x | x0=0x%x x1=0x%x x2=0x%x x3=0x%x x4=0x%x x5=0x%x" % (
        v[6], v[7] & 0xffffffff, v[0] & 0xffffffff, v[1] & 0xffffffff, v[2] & 0xffffffff,
        v[3] & 0xffffffff, v[4] & 0xffffffff, v[5] & 0xffffffff))
else:
    print("p1a not in window", _pa)


print()
print("== v1172 extra: last-run upc/x0 history ==")
vva = vec64("_g0245d_vf_va4", 4)
print("vf last4 va: %s" % " ".join(hex(x) for x in vva))
rupc = vec64("_g0245d_run_upc4", 4); rux0 = vec("_g0245d_run_ux04", 4)
print("run last4 upc: %s | x0: %s" % (" ".join(hex(x) for x in rupc), [hex(x) for x in rux0]))
if rupc[3]:
    print("HINT: upc stable=%s (same address => spin; marching => crunching)" % (len(set(x for x in rupc if x)) <= 2))


print()
print("== v1174: exception ring (exc, c0, c1lo, task, thr, tick, c1hi, cnt) ==")
en = w("_g0245d_exc_n") or 0
base = syms.get("_g0245d_exc")
print("exc_n=%s" % en)
if base is not None:
    for i in range(4):
        j = (en - 4 + i) & 3 if en >= 4 else i
        v = struct.unpack_from("<8I", win, base - WINVA + 16 * j) if False else struct.unpack_from("<8I", win, base - WINVA + 32 * j)
        print("  [%d] exc=0x%x c0=0x%x c1lo=0x%x task=0x%x thr=0x%x tick=%d c1hi=0x%x cnt=%d" % (j, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]))
print()
print("== v1174: PID1 exit1 probe (p1die) ==")
pd = syms.get("_g0245d_p1die")
if pd is not None:
    v = struct.unpack_from("<8i", win, pd - WINVA)
    print("died=%d rv=0x%x tick=%d pid=%d n=%d" % (v[0], v[1] & 0xffffffff, v[2], v[3], v[4]))
print()
print("== v1174: sampler x21/x22 ==")
g21 = vec64("_g0245d_run_g21", 4); g22 = vec64("_g0245d_run_g22", 4)
print("x21: %s" % [hex(x) for x in g21])
print("x22: %s" % [hex(x) for x in g22])


print()
print("== v1174: deep snapshot ==")
try:
    pcnt = w("_g0245d_run_pcnt") or 0
    same = w("_g0245d_run_same_n") or 0
    print("pcnt=%d same_n=%d (%.1f%% identical consecutive)" % (pcnt, same, 100.0*same/max(pcnt,1)))
    base16 = syms.get("_g0245d_run_pc16")
    pcs = struct.unpack_from("<16Q", win, base16 - WINVA) if base16 else ()
    print("pc16 ring:", " ".join(hex(x) for x in pcs))
    for r in range(4):
        bx = syms.get("_g0245d_run_x4_8")
        v = struct.unpack_from("<8Q", win, bx - WINVA + 64*r)
        print("  slot%d x0..x7: %s" % (r, " ".join(hex(x) for x in v)))
    bsp = syms.get("_g0245d_run_sp4"); blr = syms.get("_g0245d_run_lr4")
    print("  sp:", [hex(x) for x in struct.unpack_from("<4Q", win, bsp - WINVA)])
    print("  lr:", [hex(x) for x in struct.unpack_from("<4Q", win, blr - WINVA)])
except Exception as ex:
    print("v1172 parse err", ex)

print()
print("== v1174: kernel interrupted-pc ring (symbolized) ==")
kbase = w64("_g0245d_run_kbase") or 0
kpc8 = vec64("_g0245d_run_kpc8", 8)
kus8 = vec("_g0245d_run_kus8", 8)
kn8 = w("_g0245d_run_kn8") or 0
nmrun = syms.get("_g0245d_run_kpc8")
slide = (kbase - nmrun) if (kbase and nmrun) else 0
print("kbase=0x%x nm_run=0x%x slide=0x%x kn8=%s" % (kbase, nmrun or 0, slide, kn8))
for i in range(8):
    j = (kn8 - 8 + i) & 7 if kn8 >= 8 else i
    if slide and kus8[j] == 0:
        fva = (kpc8[j] - slide) & 0xffffffff
        print("  [%d] raw=0x%016x user=%s file_va=0x%08x %s" % (i, kpc8[j], kus8[j], fva, sname(fva)))
    else:
        print("  [%d] raw=0x%016x user=%s" % (i, kpc8[j], kus8[j]))

print()
print("== v1174: UFS io request ring (window2) ==")
try:
    win2 = open(TMP + r"\vals-v1188-win2.bin","rb").read()
    W2 = WIN2VA
    def w2(name):
        a = syms.get(name); off = a - W2
        return struct.unpack_from("<I", win2, off)[0] if (a and 0 <= off <= len(win2)-4) else None
    n = w2("_g0245d_io_rq_n") or 0
    print("io_rq_n=%s" % n)
    for i in range(16):
        j = (n - 16 + i) & 15 if n >= 16 else i
        lba = w2("_g0245d_io_rq_lba"); cnt = w2("_g0245d_io_rq_cnt")
        tick = w2("_g0245d_io_rq_tick"); lr = w2("_g0245d_io_rq_lr")
        base = syms["_g0245d_io_rq_lba"] - W2
        lba = struct.unpack_from("<I", win2, base + 4*j)[0]
        cnt = struct.unpack_from("<I", win2, syms["_g0245d_io_rq_cnt"] - W2 + 4*j)[0]
        tick = struct.unpack_from("<I", win2, syms["_g0245d_io_rq_tick"] - W2 + 4*j)[0]
        lr = struct.unpack_from("<I", win2, syms["_g0245d_io_rq_lr"] - W2 + 4*j)[0]
        print("  [%2d] lba=%u cnt=%u tick=%u lr=0x%08x %s" % (i, lba, cnt, tick, lr, sname(lr)))
    # v1175: poll-count rings (per request slot)
    _fq = w2("_g0245d_bm_freq") or 1
    if "_g0245d_upm_n" in syms:
        print("-- v1177 pm: regmap + gear attempts")
        rm = [struct.unpack_from("<I", win2, syms["_g0245d_ufsreg"] - W2 + 4*i)[0] for i in range(64)]
        for i in range(0, 64, 8):
            print("  reg[%02x]: %s" % (i*4, " ".join("%08x" % x for x in rm[i:i+8])))
        bf = syms["_g0245d_upm_before"] - W2
        print("  before(pwrmode,txgear,rxgear,hs,atxl,arxl,ctxl,crxl): %s" % " ".join("0x%x" % struct.unpack_from("<I", win2, bf+4*i)[0] for i in range(8)))
        tf = syms["_g0245d_upm_try"] - W2
        print("  try0..8(st,rb,ok x3): %s" % " ".join("0x%x" % struct.unpack_from("<I", win2, tf+4*i)[0] for i in range(9)))
        af = syms["_g0245d_upm_after"] - W2
        print("  after(pwrmode,txgear,rxgear,hs,atxl,arxl): %s" % " ".join("0x%x" % struct.unpack_from("<I", win2, af+4*i)[0] for i in range(6)))
        n = w2("_g0245d_upm_n") or 0
        lf = syms["_g0245d_upm_log"] - W2
        print("  pm_n=%u log: %s" % (n, " ".join("0x%x" % struct.unpack_from("<I", win2, lf+4*i)[0] for i in range(16))))
        pf = syms["_g0245d_upm_bench"] - W2
        print("  upm_bench(ms): %s" % " ".join("%.3f" % (struct.unpack_from("<I", win2, pf+4*i)[0]*1000.0/_fq) for i in range(16)))
        cf = syms["_g0245d_upm_bok"] - W2
        print("  upm_bok: %s" % " ".join(str(struct.unpack_from("<I", win2, cf+4*i)[0]) for i in range(16)))
    if "_g0245d_bm_cnt" in syms:
        frq = w2("_g0245d_bm_freq") or 0
        print("-- v1176 boot bench: freq=%s cnt=%s" % (frq, w2("_g0245d_bm_cnt")))
        fa = syms["_g0245d_bm_a"] - W2
        for i in range(32):
            t = struct.unpack_from("<I", win2, fa + 4*i)[0]
            okb = struct.unpack_from("<I", win2, syms["_g0245d_bm_b"] - W2 + 4*i)[0]
            print("  bench same-lba[%2d] dt=%u ticks (%.3f ms) ok=%u" % (i, t, t*1000.0/max(frq,1), okb))
        fseq = syms["_g0245d_bm_seq"] - W2
        for i in range(16):
            t = struct.unpack_from("<I", win2, fseq + 4*i)[0]
            print("  bench seq[%2d] dt=%u ticks (%.3f ms)" % (i, t, t*1000.0/max(frq,1)))
        fti = w2("_g0245d_cmd_ti") or 0
        print("  cmd_ti=%s  last16 tclr/tpoll:" % fti)
        for i in range(16):
            j = (fti - 16 + i) & 15 if fti >= 16 else i
            tc = struct.unpack_from("<I", win2, syms["_g0245d_cmd_tclr"] - W2 + 4*j)[0]
            tp = struct.unpack_from("<I", win2, syms["_g0245d_cmd_tpoll"] - W2 + 4*j)[0]
            print("  [%2d] tclr=%u tpoll=%u (%.3f / %.3f ms)" % (i, tc, tp, tc*1000.0/max(frq,1), tp*1000.0/max(frq,1)))
    if "_g0245d_cm_wis" in syms:
        print("-- v1175 poll counts per req slot: slot n wis wdb")
        for i in range(16):
            j = (n - 16 + i) & 15 if n >= 16 else i
            wis = struct.unpack_from("<I", win2, syms["_g0245d_cm_wis"] - W2 + 4*j)[0]
            wdb = struct.unpack_from("<I", win2, syms["_g0245d_cm_wdb"] - W2 + 4*j)[0]
            cn = struct.unpack_from("<I", win2, syms["_g0245d_cm_n"] - W2 + 4*j)[0]
            print("  [%2d] n=%u wis=%u wdb=%u" % (i, cn, wis, wdb))
except Exception as e:
    print("win2 parse failed:", repr(e))


print()
print("== v1180: csops ring (ops, pid, err, retflags) ==")
cn = w("_g0245d_cso_n") or 0
cb = syms.get("_g0245d_cso")
print("cso_n=%d" % cn)
if cb:
    for k in range(max(0, cn-16), cn):
        i = k & 15
        o,pd,er,rf = struct.unpack_from("<4I", win, cb-WINVA+16*i)
        print("  #%d ops=%d(0x%x) pid=%d err=%d retflags=0x%x%s" % (k,o,o,pd,er,rf, " PB!" if (o==0 and rf & 0x04000000) else ""))

print("== v1180: exec platform ring (pid, plat, csflags, task_pb) ==")
pbn = w("_g0245d_pb_n") or 0
pbb = syms.get("_g0245d_pb")
print("pb_n=%d" % pbn)
if pbb:
    for k in range(max(0,pbn-16), pbn):
        i = k & 15
        a,b,c,dd = struct.unpack_from("<4I", win, pbb-WINVA+16*i)
        print("  #%d pid=%d plat=%d csflags=0x%x taskpb=%d" % (k,a,b,c,dd))

print("== v1180: blob_add ring (err, have_ro, csb_flags, csb_plat) ==")
an = w("_g0245d_csa_n") or 0
aa = syms.get("_g0245d_csa")
print("csa_n=%d" % an)
if aa:
    for k in range(max(0,an-16), an):
        i = k & 15
        e,r,f,pl = struct.unpack_from("<4I", win, aa-WINVA+16*i)
        print("  #%d err=%d ro=%d flags=0x%x plat=%d" % (k,e,r,f,pl))


print("== v1188: exception ring with user pc/lr ==")
_en = w("_g0245d_exc_n") or 0
_eb = syms.get("_g0245d_exc")
_pb = syms.get("_g0245d_exc_pc4"); _lb = syms.get("_g0245d_exc_lr4")
for k in range(max(0,_en-4), _en):
    i = k & 3
    if _eb:
        v = struct.unpack_from("<8I", win, _eb-WINVA+32*i)
        pc = struct.unpack_from("<Q", win, _pb-WINVA+8*i)[0] if _pb else 0
        lr = struct.unpack_from("<Q", win, _lb-WINVA+8*i)[0] if _lb else 0
        _sp = struct.unpack_from("<Q", win, syms["_g0245d_exc_sp4"]-WINVA+8*i)[0] if syms.get("_g0245d_exc_sp4") else 0
        _far = struct.unpack_from("<Q", win, syms["_g0245d_exc_far4"]-WINVA+8*i)[0] if syms.get("_g0245d_exc_far4") else 0
        _esr = struct.unpack_from("<I", win, syms["_g0245d_exc_esr4"]-WINVA+4*i)[0] if syms.get("_g0245d_exc_esr4") else 0
        _exn = struct.unpack_from("<I", win, syms["_g0245d_exc_exn4"]-WINVA+4*i)[0] if syms.get("_g0245d_exc_exn4") else 0
        _xs = [struct.unpack_from("<Q", win, syms["_g0245d_exc_x4"]-WINVA+32*i+8*j)[0] for j in range(4)] if syms.get("_g0245d_exc_x4") else [0,0,0,0]
        print("  #%d exc=0x%x c0=0x%x addr=0x%x task=0x%x thr=0x%x tick=%d cnt=%d pc=0x%x lr=0x%x" % (k, v[0], v[1], ((v[6]<<32)|v[2]), v[3], v[4], v[5], v[7], pc, lr))
        print("      sp=0x%x far=0x%x esr=0x%x exn=%d x0=0x%x x1=0x%x x2=0x%x x3=0x%x" % (_sp,_far,_esr,_exn,_xs[0],_xs[1],_xs[2],_xs[3]))


print("== v1188: failed vm_fault ring (va, kr, tick, ty, pc, lr) ==")
_fn = w("_g0245d_vff_n") or 0
print("vff_n=%d" % _fn)
for k in range(max(0,_fn-4), _fn):
    i = k & 3
    va = struct.unpack_from("<Q", win, syms["_g0245d_vff_va4"]-WINVA+8*i)[0] if syms.get("_g0245d_vff_va4") else 0
    pc = struct.unpack_from("<Q", win, syms["_g0245d_vff_pc4"]-WINVA+8*i)[0] if syms.get("_g0245d_vff_pc4") else 0
    lr = struct.unpack_from("<Q", win, syms["_g0245d_vff_lr4"]-WINVA+8*i)[0] if syms.get("_g0245d_vff_lr4") else 0
    kr = struct.unpack_from("<I", win, syms["_g0245d_vff_kr4"]-WINVA+4*i)[0] if syms.get("_g0245d_vff_kr4") else 0
    tk = struct.unpack_from("<I", win, syms["_g0245d_vff_tick4"]-WINVA+4*i)[0] if syms.get("_g0245d_vff_tick4") else 0
    ty = struct.unpack_from("<I", win, syms["_g0245d_vff_ty4"]-WINVA+4*i)[0] if syms.get("_g0245d_vff_ty4") else 0
    print("  #%d va=0x%x kr=%d tick=%d ty=%d pc=0x%x lr=0x%x" % (k, va, kr, tk, ty, pc, lr))


print("== v1188: exec image bases ring (pid, head, dyldhead, max_vm, task) ==")
_en2 = w("_g0245d_exi_n") or 0
_eb2 = syms.get("_g0245d_exi")
print("exi_n=%d" % _en2)
if _eb2:
    for k in range(max(0,_en2-8), _en2):
        i = k & 7
        v = struct.unpack_from("<5Q", win, _eb2-WINVA+40*i)
        print("  #%d pid=%d head=0x%x dyldhead=0x%x maxvm=0x%x task=0x%x" % (k, v[0], v[1], v[2], v[3], v[4]))


print("== v1188: exec all_image_info ring (pid, aii_addr, aii_size) ==")
_an = w("_g0245d_aii_n") or 0
_ab = syms.get("_g0245d_aii")
print("aii_n=%d" % _an)
if _ab:
    for k in range(max(0,_an-8), _an):
        i = k & 7
        v = struct.unpack_from("<3Q", win, _ab-WINVA+24*i)
        print("  #%d pid=%d aii=0x%x size=0x%x" % (k, v[0], v[1], v[2]))

print("== v1188: proc_set_dyld_images (buf, size, old_addr, old_size, old struct qwords) ==")
_sn = w("_g0245d_sdai_n") or 0
_se = w("_g0245d_sdai_e") or 0
_sb = syms.get("_g0245d_sdai")
print("sdai_n=%d err=%d" % (_sn, _se))
if _sb:
    v = struct.unpack_from("<12Q", win, _sb-WINVA)
    print("  buf=0x%x size=0x%x old=0x%x oldsz=0x%x" % (v[0], v[1], v[2], v[3]))
    print("  old[0..3]=%s" % " ".join("0x%x" % x for x in v[4:8]))
    print("  old[4..7]=%s" % " ".join("0x%x" % x for x in v[8:12]))


print("== v1188: fault-time pmap/copyin probe ==")
_pn = w("_g0245d_pmx_n") or 0
_pb = syms.get("_g0245d_pmx")
print("pmx_n=%d" % _pn)
if _pb:
    v = struct.unpack_from("<16Q", win, _pb-WINVA)
    print("  va_self=0x%x pa_self=0x%x  va_l=0x%x pa_l=0x%x" % (v[0], v[1], v[2], v[3]))
    print("  copyin_ret=%d gpi=0x%x pa_d0_self=0x%x pa_d0_l=0x%x" % (v[4], v[13], v[14], v[15]))
    print("  aii[0..3]=%s" % " ".join("0x%x" % x for x in v[5:9]))
    print("  aii[4..7]=%s" % " ".join("0x%x" % x for x in v[9:13]))


print("== v1189: __DATA page contents at fault time ==")
for nm, cnt in (("_g0245d_d0", 16), ("_g0245d_d1", 8)):
    _bb = syms.get(nm)
    if _bb:
        v = struct.unpack_from("<%dQ" % cnt, win, _bb-WINVA)
        print(" %s: %s" % (nm, " ".join("0x%x" % x for x in v[:8])))
        if cnt > 8:
            print("      %s" % " ".join("0x%x" % x for x in v[8:]))


print("== v1190: COW decision ring (vm_fault.c branches) ==")
_cn = w("_g0245d_cowf_n") or 0
_cb = syms.get("_g0245d_cowf")
BRNAME = {1: "A:nocow-FastPmapEnter", 2: "B:cow-copy", 3: "C:push-slow", 4: "D:copy-delay-slow"}
print("cowf_n=%d" % _cn)
if _cb:
    for i in range(min(_cn, 128)):
        v = struct.unpack_from("<6Q", win, _cb-WINVA+48*i)
        br = v[5] >> 32; ft = v[5] & 0xffffffff
        print("  #%02d va=0x%x obj=0x%x cur=0x%x objcopy=0x%x curcopy=0x%x ft=0x%x %s" % (
            i, v[0], v[1], v[2], v[3], v[4], ft, BRNAME.get(br, str(br))))


print("== v1191: write-map-over-external-object ring (vm_fault_enter) ==")
_wn = w("_g0245d_wfb_n") or 0
_wb = syms.get("_g0245d_wfb")
print("wfb_n=%d" % _wn)
if _wb:
    for i in range(min(_wn, 128)):
        v = struct.unpack_from("<6Q", win, _wb-WINVA+48*i)
        print("  #%02d va=0x%x obj=0x%x m=0x%x prot=0x%x caller=0x%x shadow=0x%x copy=0x%x" % (
            i, v[0], v[1], v[3], v[2] & 0xffffffff, v[2] >> 32, v[4], v[5]))


print("== v1192: dyld-window writable-mapping ring (vm_fault_enter) ==")
_dn = w("_g0245d_dyr_n") or 0
_dyb = syms.get("_g0245d_dyr")
print("dyr_n=%d dy_n=%d" % (_dn, w("_g0245d_dy_n") or 0))
_dy = syms.get("_g0245d_dy")
if _dy:
    for i in range(4):
        a0, a1 = struct.unpack_from("<2Q", win, _dy-WINVA+16*i)
        if a0 or a1: print("  win[%d] 0x%x - 0x%x" % (i, a0, a1))
if _dyb:
    for i in range(min(_dn, 128)):
        v = struct.unpack_from("<8Q", win, _dyb-WINVA+64*i)
        print("  #%02d va=0x%x prot=0x%x caller=0x%x m=0x%x obj=0x%x shad=0x%x copy=0x%x int=%d pa=0x%x" % (
            i, v[0], v[1] & 0xffffffff, v[1] >> 32, v[2], v[3], v[4], v[5], v[6], v[7]))


print("== v1193: pmap_enter ring for dyld DATA pages (>=+0x88000) ==")
_pn2 = w("_g0245d_pei_n") or 0
_pb2 = syms.get("_g0245d_pei")
print("pei_n=%d" % _pn2)
if _pb2:
    for i in range(min(_pn2, 64)):
        v = struct.unpack_from("<8Q", win, _pb2-WINVA+64*i)
        print("  #%02d va=0x%x pa=0x%x prot=0x%x ft=0x%x lr0=%s lr1=%s lr2=%s fl=0x%x opt=0x%x" % (
            i, v[0], v[1], v[2] & 0xffffffff, v[2] >> 32,
            sname(v[3] & 0xffffffff), sname(v[4] & 0xffffffff), sname(v[5] & 0xffffffff), v[6], v[7]))


print("== v1195: write-perm faults diverted to vm_fault COW ==")
_dsn = w("_g0245d_dys_n") or 0
_dsb = syms.get("_g0245d_dys")
print("dys_n=%d" % _dsn)
if _dsb:
    for i in range(min(_dsn, 32)):
        v = struct.unpack_from("<4Q", win, _dsb-WINVA+32*i)
        print("  #%02d va=0x%x ft=0x%x fc=0x%x pmap=0x%x" % (i, v[0], v[1], v[2], v[3]))


print("== v1195: extra state ==")
print("dstab_n(total diverted)=%d dyrp_i=%d" % (w("_g0245d_dstab_n") or 0, w("_g0245d_dyrp_i") or 0))
_rpb = syms.get("_g0245d_dyrp")
if _rpb:
    for i in range(8):
        a0, a1 = struct.unpack_from("<2Q", win, _rpb-WINVA+16*i)
        if a0: print("  rp[%d] va=0x%x n=%d" % (i, a0, a1))
_a2b = syms.get("_g0245d_a2")
if _a2b:
    print("== v1195: aii+0x40..0x140 (fsck) ==")
    for i in range(32):
        v = struct.unpack_from("<Q", win, _a2b-WINVA+8*i)
        if v[0]: print("  aii+0x%02x = 0x%016x" % (0x40+8*i, v[0]))


print("== v1196: userland writes to fd 1/2 ==")
_un = w("_g0245d_uw_n") or 0
_ub = syms.get("_g0245d_uw")
print("uw_n=%d" % _un)
if _ub:
    for i in range(min(_un, 24)):
        raw = win[_ub-WINVA+128*i : _ub-WINVA+128*i+124]
        raw = raw.split(b"\0")[0]
        print("  [%02d] %s" % (i, raw.decode("latin1").replace("\n", " / ")[:150]))


print("== v1201: failing syscalls (pid>=3, rolling32) ==")
_fn = w("_g0245d_fsc_n") or 0
_fb = syms.get("_g0245d_fsc")
_fpb = syms.get("_g0245d_fscp")
print("fsc_n=%d" % _fn)
if _fb:
    _start = _fn % 32 if _fn > 32 else 0
    _tot = min(_fn, 32)
    for k in range(_tot):
        i = (_start + k) % 32
        c0, c1, c2 = struct.unpack_from("<3Q", win, _fb-WINVA+24*i)
        pp = b""
        if _fpb:
            pp = win[_fpb-WINVA+40*i:_fpb-WINVA+40*i+39].split(b"\0")[0]
        print("  #%02d sc=%d err=%d pid=%d path=%s" % (k, c0, c1, c2, pp.decode("latin1")[:60]))


print("== v1200: entitlement names (amfi==NULL oracle) ==")
_en = w("_g0245d_ent_n") or 0
_eb = syms.get("_g0245d_ent")
print("ent_n=%d" % _en)
if _eb:
    for i in range(min(_en, 16)):
        print("  ent[%02d]=%s" % (i, win[_eb-WINVA+40*i:_eb-WINVA+40*i+40].split(b"\0")[0].decode("latin1")))
