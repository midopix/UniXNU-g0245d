# -*- coding: utf-8 -*-
# v1095: 900E dump channel is gone because v1093 no longer crashes into the
# dump mode -- the kernel stays alive and busy on the panel.  Add a panel
# report (pin rows 24/25) drawn from g0245d_hb() so a photo of the screen
# tells:  a p<pn_n> r<rs_n> n<ring2_n>   -> rs_n > 50 means slice IOMedia
# registered (v1092 was 50);  b g<IOGUID code> f<IOFDisk code> m<MBSC code>
# x<nxsb>  -> g=3 means IOGUIDPartitionScheme startCandidate returned TRUE.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_report" in src:
    print("SKIP", ARM)
else:
    old = '''\t\t}
\t}
\tg0245d_con_sync();
\tg0245d_con_row = save_row;
\tg0245d_con_col = save_col;
}

/* g0245d v651: the real watchdog.'''
    new = '''\t\t}
\t}
\tg0245d_con_sync();
\tg0245d_con_row = save_row;
\tg0245d_con_col = save_col;
\tg0245d_report();
}

/* g0245d v1095: panel report of the v1093 suppression outcome.
 * Row a: pn_n (probe/start events), rs_n (registerService calls; >50 means a
 * slice IOMedia registered), ring2_n (trace ring count).  Row b: result code
 * of the last IOGUID* / IOFDisk* / IOMediaBSD* pn-ring entry (0 probe-nil,
 * 1 probe-hit, 2 start-enter, 3 start-ok, 4 start-fail, 8 suppressed,
 * 15 none) and the NXSB magic flag. */
static char *
g0245d_report_u(char *p, unsigned int v)
{
\tchar t[12];
\tunsigned int i = 0;

\tif (v == 0u) { *p++ = '0'; return p; }
\twhile (v != 0u && i < 11u) { t[i++] = (char)('0' + (v % 10u)); v /= 10u; }
\twhile (i > 0u) { *p++ = t[--i]; }
\treturn p;
}

G0245D_NOSSP void
g0245d_report(void)
{
\tchar buf[96];
\tchar *p;
\tunsigned int i, gcode = 15u, fcode = 15u, bcode = 15u;
\textern char g0245d_pn[16][24];
\textern unsigned int g0245d_pnr[16];
\textern unsigned int g0245d_pn_n;
\textern unsigned int g0245d_rs_n;
\textern unsigned int g0245d_ring2_n;
\textern unsigned int g0245d_nxsb;

\tif (!g0245d_con_ready) { return; }
\tfor (i = 0u; i < 16u; i++) {
\t\tconst char *s = g0245d_pn[i];
\t\tif (s[0] == 'I' && s[1] == 'O' && s[2] == 'G' && s[3] == 'U') { gcode = g0245d_pnr[i]; }
\t\tif (s[0] == 'I' && s[1] == 'O' && s[2] == 'F' && s[3] == 'D') { fcode = g0245d_pnr[i]; }
\t\tif (s[0] == 'I' && s[1] == 'O' && s[2] == 'M' && s[3] == 'e' && s[7] == 'B') { bcode = g0245d_pnr[i]; }
\t}
\tp = buf;
\tp = g0245d_pin_s(p, "a p");
\tp = g0245d_report_u(p, g0245d_pn_n & 0xffffu);
\tp = g0245d_pin_s(p, " r");
\tp = g0245d_report_u(p, g0245d_rs_n & 0xffffu);
\tp = g0245d_pin_s(p, " n");
\tp = g0245d_report_u(p, g0245d_ring2_n & 0xfffffu);
\t*p = 0;
\tg0245d_pin_draw(24, buf);
\tp = buf;
\tp = g0245d_pin_s(p, "b g");
\tp = g0245d_report_u(p, gcode);
\tp = g0245d_pin_s(p, " f");
\tp = g0245d_report_u(p, fcode);
\tp = g0245d_pin_s(p, " m");
\tp = g0245d_report_u(p, bcode);
\tp = g0245d_pin_s(p, " x");
\tp = g0245d_report_u(p, g0245d_nxsb);
\t*p = 0;
\tg0245d_pin_draw(25, buf);
}

/* g0245d v651: the real watchdog.'''
    c = src.count(old)
    assert c == 1, "anchor count=%d" % c
    src = src.replace(old, new)
    # forward declaration so g0245d_hb can call g0245d_report (defined below it)
    old2 = "g0245d_hb(void)\n{\n"
    new2 = "G0245D_NOSSP void g0245d_report(void);\n\nvoid\ng0245d_hb(void)\n{\n"
    c2 = src.count(old2)
    assert c2 == 1, "hb anchor count=%d" % c2
    src = src.replace(old2, new2)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)
print("PATCH1095 DONE")
