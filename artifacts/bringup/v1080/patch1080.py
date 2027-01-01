# -*- coding: utf-8 -*-
# v1080: ring ends at "v1079 A3 pre-unlock1" in loadKextWithIdentifier ->
# left to do: IORecursiveLockUnlock + return + caller.
# Stamp after-unlock/pre-return, and the 3 candidate callers:
#   OSKext.cpp:4010 (user-space load request), IOCatalogue::isModuleLoaded,
#   bootstrap.cpp loadKernelComponentKexts.
W = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
OKX = W + "/libkern/c++/OSKext.cpp"
CAT = W + "/iokit/Kernel/IOCatalogue.cpp"
BSP = W + "/libsa/bootstrap.cpp"

def load(p):
    return open(p, "r", encoding="utf-8").read()

def rep(src, old, new, n_expect=1, tag=""):
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    return src.replace(old, new)

src = load(OKX)
if "v1080 A4 post-unlock1" in src:
    print("PATCH1080 SKIP: already applied")
    raise SystemExit(0)

# --- OSKext.cpp: after unlock + pre-return
src = rep(src, '''	g0245d_trace_lit("v1079 A3 pre-unlock1");

	IORecursiveLockUnlock(sKextLock);

	return result;
}
''', '''	g0245d_trace_lit("v1079 A3 pre-unlock1");

	IORecursiveLockUnlock(sKextLock);
	g0245d_trace_lit("v1080 A4 post-unlock1");

	g0245d_trace_lit("v1080 A5 pre-return1");
	return result;
}
''', 1, "A4/A5")

# --- OSKext.cpp: user-space request handler (line ~4010)
src = rep(src, '''	result = OSKext::loadKextWithIdentifier(
		kextIdentifier,
		/* kextRef */ NULL,
		/* allowDefer */ false,
		delayAutounload,
		startKextExcludeLevel,
		startMatchingExcludeLevel,
		personalityNames);
	if (result != kOSReturnSuccess) {
		goto finish;
	}
''', '''	g0245d_trace_lit("v1080 C0 pre req-load");
	result = OSKext::loadKextWithIdentifier(
		kextIdentifier,
		/* kextRef */ NULL,
		/* allowDefer */ false,
		delayAutounload,
		startKextExcludeLevel,
		startMatchingExcludeLevel,
		personalityNames);
	g0245d_trace_lit("v1080 C1 post req-load");
	if (result != kOSReturnSuccess) {
		goto finish;
	}
''', 1, "C0/C1")

open(OKX, "w", encoding="utf-8").write(src)
print("OSKext.cpp OK (A4 A5 C0 C1)")

# --- IOCatalogue.cpp
cat = load(CAT)
if "v1080 D0 pre cat-load" not in cat:
    cat = rep(cat, '''#include <kern/host.h>
''', '''#include <kern/host.h>
extern "C" void g0245d_trace_lit(const char *label);
''', 1, "cat-decl")
    cat = rep(cat, '''		ret = OSKext::loadKextWithIdentifier(moduleName, kextRef);
''', '''		g0245d_trace_lit("v1080 D0 pre cat-load");
		ret = OSKext::loadKextWithIdentifier(moduleName, kextRef);
		g0245d_trace_lit("v1080 D1 post cat-load");
''', 1, "D0/D1")
    cat = rep(cat, '''			ret = OSKext::loadKextWithIdentifier(moduleDextName, dextRef);
''', '''			g0245d_trace_lit("v1080 D2 pre cat-dext");
			ret = OSKext::loadKextWithIdentifier(moduleDextName, dextRef);
			g0245d_trace_lit("v1080 D3 post cat-dext");
''', 1, "D2/D3")
    open(CAT, "w", encoding="utf-8").write(cat)
    print("IOCatalogue.cpp OK (D0 D1 D2 D3)")
else:
    print("IOCatalogue.cpp already")

# --- bootstrap.cpp
bsp = load(BSP)
if "v1080 E0 pre bootstrap load" not in bsp:
    bsp = rep(bsp, '''#include <libkern/OSKextLibPrivate.h>
''', '''#include <libkern/OSKextLibPrivate.h>
extern "C" void g0245d_trace_lit(const char *label);
''', 1, "bsp-decl")
    bsp = rep(bsp, '''		if (theKext) {
			if (kOSReturnSuccess != OSKext::loadKextWithIdentifier(
				    *kextIDPtr, /* allowDefer */ false)) {
''', '''		if (theKext) {
			g0245d_trace_lit("v1080 E0 pre bootstrap load");
			if (kOSReturnSuccess != OSKext::loadKextWithIdentifier(
				    *kextIDPtr, /* allowDefer */ false)) {
''', 1, "E0")
    open(BSP, "w", encoding="utf-8").write(bsp)
    print("bootstrap.cpp OK (E0)")
else:
    print("bootstrap.cpp already")

print("PATCH1080 DONE")
