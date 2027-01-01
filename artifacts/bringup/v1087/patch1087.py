# -*- coding: utf-8 -*-
# v1087: rootdiag diagnostics were pinned to panel rows + dynamic trace
# buffers (unresolvable ptr=0x33.. entries). Mirror them into a window-
# readable global g0245d_diag[8][80] and make the IOFindBSDRoot wait-loop
# stamps visible in the ring.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
BSD = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/bsddev/IOKitBSDInit.cpp"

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
    ("diagdef",
     '''unsigned int  g0245d_tmr[16];     /* v1086: timer/GIC snapshot from IOFindBSDRoot */
''',
     '''unsigned int  g0245d_tmr[16];     /* v1086: timer/GIC snapshot from IOFindBSDRoot */
char         g0245d_diag[8][80];    /* v1087: rootdiag text slots, 900E-readable */
void
g0245d_diag_put(unsigned int i, const char *s)
{
	unsigned int k;
	if (i > 7u) { return; }
	if (s == 0) { g0245d_diag[i][0] = 0; return; }
	for (k = 0; k < 79u && s[k] != 0; k++) { g0245d_diag[i][k] = s[k]; }
	g0245d_diag[i][k] = 0;
}
'''),
], "g0245d_diag[8][80]")

patch(BSD, [
    ("classes",
     '''	g0245d_pin_text(23, buf);  /* v782: grid moved, row 47 visible */
''',
     '''	g0245d_pin_text(23, buf);  /* v782: grid moved, row 47 visible */
	{ extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(0, buf); }
'''),
    ("iostats",
     '''	g0245d_pin_text(24, buf);
''',
     '''	g0245d_pin_text(24, buf);
	{ extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(1, buf); }
'''),
    ("Mrow",
     '''	  g0245d_pin_text(1, v986b);
''',
     '''	  g0245d_pin_text(1, v986b);
	  { extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(3, v986b); }
'''),
    ("Wrow",
     '''	    g0245d_pin_text(2, v986b); }
''',
     '''	    g0245d_pin_text(2, v986b);
	    { extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(4, v986b); } }
'''),
    ("Frow",
     '''	    g0245d_pin_text(3, v986b); }
''',
     '''	    g0245d_pin_text(3, v986b);
	    { extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(5, v986b); } }
'''),
    ("ufsrow",
     '''		g0245d_pin_text(27, buf);
''',
     '''		g0245d_pin_text(27, buf);
		{ extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(2, buf); }
'''),
    ("matchrow",
     '''	g0245d_pin_text(25, buf);
''',
     '''	g0245d_pin_text(25, buf);
	{ extern "C" void g0245d_diag_put(unsigned int, const char *); g0245d_diag_put(6, buf); }
'''),
    ("fbrwaiting",
     '''	{ extern void g0245d_trace(const char *);
	  g0245d_trace("v281 fbr waiting"); }
''',
     '''	{ extern void g0245d_trace_lit(const char *);
	  g0245d_trace_lit("v1087 fbr waiting"); }
'''),
    ("fbrfound",
     '''	{ extern void g0245d_trace(const char *);
	  g0245d_trace("v281 fbr found"); }
''',
     '''	{ extern void g0245d_trace_lit(const char *);
	  g0245d_trace_lit("v1087 fbr found"); }
'''),
], "g0245d_diag_put(0, buf)")

print("PATCH1087 DONE")
