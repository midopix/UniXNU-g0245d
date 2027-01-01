# -*- coding: utf-8 -*-
# v1081: v1080 ring ends at "v1080 D1 post cat-load" (IOCatalogue::isModuleLoaded).
# Caller chain: IOCatalogue::isModuleLoaded <- IOService::probeCandidates (line 3952).
# Cover: F0/F1 (isModuleLoaded tail), the probeCandidates loop tail,
# familyMatches -> startCandidate -> start, and startCandidate entry/attach.
W = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
CAT = W + "/iokit/Kernel/IOCatalogue.cpp"
IOS = W + "/iokit/Kernel/IOService.cpp"

def rep(src, old, new, n_expect=1, tag=""):
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    return src.replace(old, new)

cat = open(CAT, "r", encoding="utf-8").read()
if "v1081 F0 deferred-false" in cat:
    print("PATCH1081 SKIP: already applied")
    raise SystemExit(0)

cat = rep(cat, '''		if (kOSKextReturnDeferred == ret) {
			// a request has been queued but the module isn't necessarily
			// loaded yet, so stall.
			return false;
		}
''', '''		if (kOSKextReturnDeferred == ret) {
			// a request has been queued but the module isn't necessarily
			// loaded yet, so stall.
			g0245d_trace_lit("v1081 F0 deferred-false");
			return false;
		}
''', 1, "F0")
cat = rep(cat, '''		// module is present or never will be
		return true;
	}
''', '''		// module is present or never will be
		g0245d_trace_lit("v1081 F1 ret-true");
		return true;
	}
''', 1, "F1")
open(CAT, "w", encoding="utf-8").write(cat)
print("IOCatalogue OK F0 F1")

ios = open(IOS, "r", encoding="utf-8").read()
if 'extern "C" void g0245d_trace_lit' not in ios:
    ios = rep(ios, '''#include <kern/cs_blobs.h>
''', '''#include <kern/cs_blobs.h>
extern "C" void g0245d_trace_lit(const char *label);
''', 1, "ios-decl")

ios = rep(ios, '''			needReloc = (false == gIOCatalogue->isModuleLoaded( match, &kextRef ));
''', '''			needReloc = (false == gIOCatalogue->isModuleLoaded( match, &kextRef ));
			g0245d_trace_lit(needReloc ? "v1081 G9 needReloc" : "v1081 G0 noReloc");
''', 1, "G9/G0")

ios = rep(ios, '''		} while (false);

		OSSafeReleaseNULL(client);
''', '''		} while (false);
		g0245d_trace_lit("v1081 G2 match-iter-end");

		OSSafeReleaseNULL(client);
''', 1, "G2")

ios = rep(ios, '''	OSSafeReleaseNULL(matches);
	OSSafeReleaseNULL(rematchCountProp);
''', '''	OSSafeReleaseNULL(matches);
	OSSafeReleaseNULL(rematchCountProp);
	g0245d_trace_lit("v1081 G3 matches-loop-done");
''', 1, "G3")

ios = rep(ios, '''		familyMatches->release();
		familyMatches = NULL;
	}
''', '''		familyMatches->release();
		familyMatches = NULL;
	}
	g0245d_trace_lit("v1081 G4 pre-startphase");
''', 1, "G4")

ios = rep(ios, '''						started = startCandidate( inst );
''', '''						g0245d_trace_lit("v1081 G5 pre startCandidate");
						started = startCandidate( inst );
						g0245d_trace_lit( started ? "v1081 G6 startCandidate-ok" : "v1081 G6 startCandidate-fail" );
''', 1, "G5/G6")

ios = rep(ios, '''		iter->release();
	}

	OSSafeReleaseNULL(prop1);
''', '''		iter->release();
	}
	g0245d_trace_lit("v1081 G7 pre-tail");

	OSSafeReleaseNULL(prop1);
''', 1, "G7")

ios = rep(ios, '''	unlockForArbitration();

	if (startDict) {
		startDict->release();
	}
}
''', '''	unlockForArbitration();

	if (startDict) {
		startDict->release();
	}
	g0245d_trace_lit("v1081 G8 probeCandidates-end");
}
''', 1, "G8")

ios = rep(ios, '''	g0245d_io_c++;
''', '''	g0245d_io_c++;
	g0245d_trace_lit("v1081 H0 startCandidate-enter");
''', 1, "H0")

ios = rep(ios, '''	g0245d_io_a++;
''', '''	g0245d_io_a++;
	g0245d_trace_lit("v1081 H1 attach-ok");
''', 1, "H1")

open(IOS, "w", encoding="utf-8").write(ios)
print("IOService OK G9 G0 G2 G3 G4 G5 G6 G7 G8 H0 H1")
print("PATCH1081 DONE")
