# -*- coding: utf-8 -*-
# v1079: v1078 ring ends at "v1078 w pre-loadreturn" (OSKext::load() about to
# return).  The load() callers are the two user-space request paths:
#   OSKext::loadKextWithIdentifier  (result = theKext->load(startOpt,...))
#   OSKext::loadKextFromKC          (result = theKext->load(startKextExcludeLevel,...))
# Stamp both entry/exit chains.
OKX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/libkern/c++/OSKext.cpp"
src = open(OKX, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    global src
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    src = src.replace(old, new)

if "v1079 A0 pre load1" in src:
    print("PATCH1079 SKIP: already applied")
    raise SystemExit(0)

# --- path 1: loadKextWithIdentifier (line ~6017)
rep('''	result = theKext->load(startOpt, startMatchingOpt, personalityNames);

	if (result != kOSReturnSuccess) {
''', '''	g0245d_trace_lit("v1079 A0 pre load1");
	result = theKext->load(startOpt, startMatchingOpt, personalityNames);
	g0245d_trace_lit("v1079 A1 post load1");

	if (result != kOSReturnSuccess) {
''', 1, "A0/A1")

rep('''finish:
	if ((kOSReturnSuccess == result) && kextRef) {
		*kextRef = theKext;
		theKext->matchingRefCount++;
		theKext->retain();
	}

	IORecursiveLockUnlock(sKextLock);

	return result;
}
''', '''finish:
	g0245d_trace_lit("v1079 A2 finish1");
	if ((kOSReturnSuccess == result) && kextRef) {
		*kextRef = theKext;
		theKext->matchingRefCount++;
		theKext->retain();
	}
	g0245d_trace_lit("v1079 A3 pre-unlock1");

	IORecursiveLockUnlock(sKextLock);

	return result;
}
''', 1, "A2/A3")

# --- path 2: loadKextFromKC (line ~6131)
rep('''	result = theKext->load(startKextExcludeLevel,
	    startMatchingExcludeLevel, personalityNames);

	if (result != kOSReturnSuccess) {
''', '''	g0245d_trace_lit("v1079 B0 pre load2");
	result = theKext->load(startKextExcludeLevel,
	    startMatchingExcludeLevel, personalityNames);
	g0245d_trace_lit("v1079 B1 post load2");

	if (result != kOSReturnSuccess) {
''', 1, "B0/B1")

rep('''finish:
	IORecursiveLockUnlock(sKextLock);

	return result;
}

/*********************************************************************
*********************************************************************/
/* static */
OSReturn
OSKext::loadCodelessKext(OSString *kextIdentifier, OSDictionary *requestDict)
''', '''finish:
	g0245d_trace_lit("v1079 B2 finish2");
	IORecursiveLockUnlock(sKextLock);

	return result;
}

/*********************************************************************
*********************************************************************/
/* static */
OSReturn
OSKext::loadCodelessKext(OSString *kextIdentifier, OSDictionary *requestDict)
''', 1, "B2")

open(OKX, "w", encoding="utf-8").write(src)
print("PATCH1079 OK (A0 A1 A2 A3 B0 B1 B2)")
