# -*- coding: utf-8 -*-
# v1076: the v1075 ring ends at "v1075 startfunc ret" (IOSurface's kext).
# After startfunc returns, OSKext::start still does: earlyInit block ->
# flags -> OSKextLog("is now started") -> return -> caller (dep loop / IPC).
# Stamp each of those so the ring shows the exact last statement.
OKX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/libkern/c++/OSKext.cpp"
src = open(OKX, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    return src.replace(old, new)

if "v1076 a post-startfunc" in src:
    print("PATCH1076 SKIP: already applied")
    raise SystemExit(0)

src = rep('''		g0245d_trace_u("v1075 startfunc ret", (unsigned int)result);
	} else {
''', '''		g0245d_trace_u("v1075 startfunc ret", (unsigned int)result);
		g0245d_trace_lit("v1076 a post-startfunc");
	} else {
''', 1, "a")

src = rep('''	flags.starting = 0;
''', '''	g0245d_trace_lit("v1076 b post-earlyinit");
	flags.starting = 0;
''', 1, "b")

src = rep('''		flags.started = 1;

		// xxx - log start error from kernel?
''', '''		flags.started = 1;
		g0245d_trace_lit("v1076 g started-set");

		// xxx - log start error from kernel?
''', 1, "g")

src = rep('''finish:
	return result;
}

/*********************************************************************
*********************************************************************/
/* static */
bool
OSKext::canUnloadKextWithIdentifier(
''', '''	g0245d_trace_lit("v1076 c pre-return");
finish:
	return result;
}

/*********************************************************************
*********************************************************************/
/* static */
bool
OSKext::canUnloadKextWithIdentifier(
''', 1, "c")

src = rep('''				OSReturn dependencyResult =
				    dependency->start(startDependenciesFlag);
''', '''				OSReturn dependencyResult =
				    dependency->start(startDependenciesFlag);
				g0245d_trace_lit("v1076 f dep ret");
''', 1, "f")

src = rep('''			result = theKext->start();
''', '''			g0245d_trace_lit("v1076 d ipc-start");
			result = theKext->start();
			g0245d_trace_u("v1076 e ipc-start ret", (unsigned int)result);
''', 1, "d/e")

open(OKX, "w", encoding="utf-8").write(src)
print("PATCH1076 OK 6 stamps (a b g c f d/e)")
