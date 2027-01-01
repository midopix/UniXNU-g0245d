# -*- coding: utf-8 -*-
# v1048: (1) fix Apple clang ';' inline-asm bug: "isb; mrs" keeps only 1st stmt.
#        (2) stage-08: use g0245d_ud_epcmd (now-functional real-time polls) for the
#            full EP0 sequence; (3) stage-09: capture first event words.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

# ---- 1. fix every broken asm string -------------------------------------
BAD = '"isb; mrs %0, cntvct_el0"'
GOOD = '"isb\\nmrs %0, cntvct_el0"'
n_bad = src.count(BAD)
assert n_bad >= 12, "expected >=12 broken asm strings, found %d" % n_bad
src = src.replace(BAD, GOOD)
assert src.count(BAD) == 0

# ---- 2. replace v1047 stage-08 inner block ------------------------------
MARK = "/* v1047: endpoints, sleep + single read (no DEPCMD polling) */"
i = src.index(MARK)
j = src.index("/* stage 09: RUN_STOP, poll for events */")
old = src[i:j]
assert "g0245d_ud_pv[16]" in old and "g0245d_ud_epcmd(d3" not in old
TAIL_ANCHOR = "\t\t}\n\t}\n\tg0245d_ud_snap(d3, q2, wr, gc);\n"
t = old.rindex(TAIL_ANCHOR)
tail = old[t:]
new_inner = '''\t\t\t/* v1048: real-timer polls via g0245d_ud_epcmd (asm '; ' bug fixed) */
\t\t\t{
\t\t\t\tunsigned int rc;
\t\t\t\tuint64_t t0, tt;

\t\t\t\tg0245d_ud_tmo = 9600000ull; /* 500 ms per command budget */
\t\t\t\tg0245d_ud_pv[0] = d3[0xc120 / 4];

\t\t\t\t/* timer sanity: 50 ms should read ~960000 ticks */
\t\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(t0));
\t\t\t\tg0245d_ud_ms(50);
\t\t\t\t__asm__ volatile("isb\\nmrs %0, cntvct_el0" : "=r"(tt));
\t\t\t\tg0245d_ud_pv[1] = (unsigned int)t0;
\t\t\t\tg0245d_ud_pv[2] = (unsigned int)(t0 >> 32);
\t\t\t\tg0245d_ud_pv[3] = (unsigned int)(tt - t0);
\t\t\t\tg0245d_ud_pv[4] = (unsigned int)((tt - t0) >> 32);

\t\t\t\t/* 1) DEPSTARTCFG(9), resource index 0 */
\t\t\t\trc = g0245d_ud_epcmd(d3, 0u, 9u, 0u, 0u, 0u);
\t\t\t\tg0245d_ud_pv[6] = g0245d_ud_epv;
\t\t\t\tg0245d_ud_pv[7] = (rc << 4) | g0245d_ud_epst;
\t\t\t\tif (rc != 0u) {
\t\t\t\t\tg0245d_ud_fail = 0x81u;
\t\t\t\t\tgoto stash;
\t\t\t\t}

\t\t\t\t/* 2) DEPCFG ep0out: control, MPS=64, completion+notready events */
\t\t\t\trc = g0245d_ud_epcmd(d3, 0u, 1u, 0x200u, 0x500u, 0u);
\t\t\t\tg0245d_ud_pv[8] = g0245d_ud_epv;
\t\t\t\tg0245d_ud_pv[9] = (rc << 4) | g0245d_ud_epst;
\t\t\t\tif (rc != 0u) {
\t\t\t\t\tg0245d_ud_fail = 0x82u;
\t\t\t\t\tgoto stash;
\t\t\t\t}

\t\t\t\t/* 3) DEPXFERCFG ep0out: 1 transfer resource */
\t\t\t\trc = g0245d_ud_epcmd(d3, 0u, 2u, 1u, 0u, 0u);
\t\t\t\tg0245d_ud_pv[10] = g0245d_ud_epv;
\t\t\t\tg0245d_ud_pv[11] = (rc << 4) | g0245d_ud_epst;
\t\t\t\tif (rc != 0u) {
\t\t\t\t\tg0245d_ud_fail = 0x83u;
\t\t\t\t\tgoto stash;
\t\t\t\t}

\t\t\t\t/* 4) DEPCFG ep0in: EP_NUMBER=1, control, MPS=64 */
\t\t\t\trc = g0245d_ud_epcmd(d3, 1u, 1u, 0x200u, 0x500u | (1u << 25), 0u);
\t\t\t\tg0245d_ud_pv[12] = g0245d_ud_epv;
\t\t\t\tg0245d_ud_pv[13] = (rc << 4) | g0245d_ud_epst;
\t\t\t\tif (rc != 0u) {
\t\t\t\t\tg0245d_ud_fail = 0x84u;
\t\t\t\t\tgoto stash;
\t\t\t\t}

\t\t\t\t/* 5) DEPXFERCFG ep0in: 1 transfer resource */
\t\t\t\trc = g0245d_ud_epcmd(d3, 1u, 2u, 1u, 0u, 0u);
\t\t\t\tg0245d_ud_pv[14] = g0245d_ud_epv;
\t\t\t\tg0245d_ud_pv[15] = (rc << 4) | g0245d_ud_epst;
\t\t\t\tif (rc != 0u) {
\t\t\t\t\tg0245d_ud_fail = 0x85u;
\t\t\t\t\tgoto stash;
\t\t\t\t}

\t\t\t\t/* 6) DALEPENA = ep0in|ep0out, then pre-run DSTS */
\t\t\t\td3[0xc720 / 4] = 3u;
\t\t\t\t__asm__ volatile("dsb sy");
\t\t\t\tg0245d_ud_ms(1);
\t\t\t\tg0245d_ud_pv[16] = d3[0xc720 / 4];
\t\t\t\tg0245d_ud_pv[17] = d3[0xc70c / 4];
'''
src = src[:i] + new_inner + tail + src[j:]

# ---- 3. stage-09: capture event words + move counters to pv[18/19] ------
OLD9 = '''\tg0245d_ud_pv[10] = (unsigned int)cnt;
\tg0245d_ud_pv[11] = d3[0xc70c / 4];
\tif (cnt == 0u) {
\t\tg0245d_ud_fail = 0x91u;
\t} else {
\t\tflush_dcache64((addr64_t)evpa, 0x1000u, 1);
\t}'''
NEW9 = '''\tg0245d_ud_pv[18] = (unsigned int)cnt;
\tg0245d_ud_pv[19] = d3[0xc70c / 4];
\tif (cnt == 0u) {
\t\tg0245d_ud_fail = 0x91u;
\t} else {
\t\tflush_dcache64((addr64_t)evpa, 0x1000u, 1);
\t\tg0245d_ud_pv[20] = ev[0];
\t\tg0245d_ud_pv[21] = ev[1];
\t\tg0245d_ud_pv[22] = ev[2];
\t\tg0245d_ud_pv[23] = ev[3];
\t}'''
assert src.count(OLD9) == 1, "stage-09 block not found uniquely"
src = src.replace(OLD9, NEW9)

# ---- 4. screen rows 5..8: show per-command results + evcnt --------------
OLDS = '''\tg0245d_usb_vals[4] = g0245d_ud_pv[0];
\tg0245d_usb_vals[5] = g0245d_ud_pv[1];
\tg0245d_usb_vals[6] = g0245d_ud_pv[3];
\tg0245d_usb_vals[7] = g0245d_ud_pv[2];
\tg0245d_usb_vals[8] = g0245d_ud_pv[4];'''
NEWS = '''\tg0245d_usb_vals[4] = g0245d_ud_pv[0];
\tg0245d_usb_vals[5] = g0245d_ud_pv[6];
\tg0245d_usb_vals[6] = g0245d_ud_pv[8];
\tg0245d_usb_vals[7] = g0245d_ud_pv[10];
\tg0245d_usb_vals[8] = g0245d_ud_pv[18];'''
assert src.count(OLDS) == 1, "snap rows not found"
src = src.replace(OLDS, NEWS)

OLDN = '''\t\t"dsts ", "dctl ", "gctl ", "phycf", "snps ",
\t\t"evcnt", "hspc ", "gdscr", "pllpd"'''
NEWN = '''\t\t"dsts ", "dctl ", "gctl ", "phycf", "snps ",
\t\t"stcfg", "dcfg0", "xcfg0", "evcnt "'''
assert src.count(OLDN) == 1, "nm[] labels not found"
src = src.replace(OLDN, NEWN)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1048 OK: fixed %d asm strings; stage08/09 replaced" % n_bad)
