# -*- coding: utf-8 -*-
# v1096: v1095's report rows (pin idx 24/25) never painted: since v813 the
# console row count is capped at 30 (1920/32 -> 30), so pin_top=15 and
# pin_n=15; g0245d_pin_draw() drops any idx >= pin_n.  Rows 0..11 are the
# only usable pin slots ((1+idx*2) < 24) because rows 24..29 belong to the
# status/ruler/probe/elt/fault lines.  Fold the whole report into ONE line
# on idx 11 (row 23):  a p<pn_n> r<rs_n> n<ring2_n> g<g> f<f> m<m> x<x>
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "v1096 oneline" in src:
    print("SKIP", ARM)
else:
    old = '''\tp = buf;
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
}'''
    new = '''\tp = buf;
\tp = g0245d_pin_s(p, "a p");
\tp = g0245d_report_u(p, g0245d_pn_n & 0xffffu);
\tp = g0245d_pin_s(p, " r");
\tp = g0245d_report_u(p, g0245d_rs_n & 0xffffu);
\tp = g0245d_pin_s(p, " n");
\tp = g0245d_report_u(p, g0245d_ring2_n & 0xfffffu);
\tp = g0245d_pin_s(p, " g");
\tp = g0245d_report_u(p, gcode);
\tp = g0245d_pin_s(p, " f");
\tp = g0245d_report_u(p, fcode);
\tp = g0245d_pin_s(p, " m");
\tp = g0245d_report_u(p, bcode);
\tp = g0245d_pin_s(p, " x");
\tp = g0245d_report_u(p, g0245d_nxsb);
\t*p = 0;
\t/* v1096 oneline: idx 11 (row 23) is the last pin slot that survives
\t * pin_n=15; rows 25..29 are the status/ruler/probe rows. */
\tg0245d_pin_draw(11, buf);
}'''
    c = src.count(old)
    assert c == 1, "anchor count=%d" % c
    src = src.replace(old, new)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)
print("PATCH1096 DONE")
