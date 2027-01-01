# -*- coding: utf-8 -*-
# v1097: v1096 drew the report via pin_draw(11) -> console row 23, but row 23
# is the idle tick line (g0245d_con_rows - 7, "e652 k=..." repainted from the
# timer interrupt), so it overwrote the report at once.  Rows 23..29 are all
# taken (tick / e646 fault / e645 elt / b307 hb / probe / ruler / status) and
# pin slots are odd rows 1..21 (idx 0..10, all used).  Draw the report on
# console row 22 -- an EVEN row inside the pin area that nothing writes --
# by writing the console directly instead of going through pin_draw().
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"

src = open(ARM, "r", encoding="utf-8").read()
if "v1097 row22" in src:
    print("SKIP", ARM)
else:
    old = '''\t*p = 0;
\t/* v1096 oneline: idx 11 (row 23) is the last pin slot that survives
\t * pin_n=15; rows 25..29 are the status/ruler/probe rows. */
\tg0245d_pin_draw(11, buf);
}'''
    new = '''\t*p = 0;
\t/* v1097 row22: row 23 (pin idx 11) is the idle tick row painted from
\t * the timer interrupt, so the report vanished at once.  Row 22 is an
\t * even row inside the pin board that nothing else writes. */
\t{
\t\tunsigned int srow = g0245d_con_row, scol = g0245d_con_col, i2;
\t\tg0245d_con_row = 22u;
\t\tg0245d_con_col = 0u;
\t\tg0245d_con_fill_row(22u);
\t\tfor (i2 = 0; buf[i2] != 0; i2++) {
\t\t\tg0245d_con_putc(buf[i2]);
\t\t}
\t\tg0245d_con_row = srow;
\t\tg0245d_con_col = scol;
\t\tg0245d_con_sync();
\t}
}'''
    c = src.count(old)
    assert c == 1, "anchor count=%d" % c
    src = src.replace(old, new)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)
print("PATCH1097 DONE")
