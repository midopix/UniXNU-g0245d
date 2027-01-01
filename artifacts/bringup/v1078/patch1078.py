# -*- coding: utf-8 -*-
# v1078: ring ends at "v1077 h load-after-start" (2nd round).  In round 1,
# after h the flow went straight to the NEXT kext's "l load-before-start"
# (no "i": the sendpers if-block was skipped) -> it took the finish: path
# (OSKextLog "loaded." + queueKextNotification + return).  Round 2 died in
# that same stretch.  Stamp every statement of it.
OKX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/libkern/c++/OSKext.cpp"
src = open(OKX, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    global src
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    src = src.replace(old, new)

if "v1078 p start-ok" in src:
    print("PATCH1078 SKIP: already applied")
    raise SystemExit(0)

# 1) start() result branch + after the block
rep('''			if (result != kOSReturnSuccess) {
				OSKextLog(this,
				    kOSKextLogErrorLevel | kOSKextLogLoadFlag,
				    "Kext %s start failed (result 0x%x).",
				    getIdentifierCString(), result);
				result = kOSKextReturnStartStopError;
			}
		}
	}
''', '''			if (result != kOSReturnSuccess) {
				g0245d_trace_lit("v1078 p start-failed");
				OSKextLog(this,
				    kOSKextLogErrorLevel | kOSKextLogLoadFlag,
				    "Kext %s start failed (result 0x%x).",
				    getIdentifierCString(), result);
				result = kOSKextReturnStartStopError;
			} else {
				g0245d_trace_lit("v1078 p start-ok");
			}
		}
	}
	g0245d_trace_lit("v1078 q after-startblock");
''', 1, "p/q")

# 2) pre-sendpers-check (unconditional stamp before the condition)
rep('''	if (result == kOSReturnSuccess && startMatchingOpt == kOSKextExcludeNone) {
		g0245d_trace_lit("v1077 i before sendpers");
''', '''	g0245d_trace_lit("v1078 s pre-sendpers-check");
	if (result == kOSReturnSuccess && startMatchingOpt == kOSKextExcludeNone) {
		g0245d_trace_lit("v1077 i before sendpers");
''', 1, "s")

# 3) finish: entry stamp
rep('''finish:

	if (result != kOSReturnSuccess) {
		OSKextLog(this,
		    kOSKextLogErrorLevel |
		    kOSKextLogLoadFlag,
		    "Kext %s failed to load (0x%x).",
		    getIdentifierCString(), (int)result);
	} else if (!alreadyLoaded) {
		OSKextLog(this,
		    kOSKextLogProgressLevel |
		    kOSKextLogLoadFlag,
		    "Kext %s loaded.",
		    getIdentifierCString());

		queueKextNotification(kKextRequestPredicateLoadNotification,
		    OSDynamicCast(OSString, bundleID.get()));
	}
	return result;
}
''', '''finish:
	g0245d_trace_lit("v1078 r load-finish");

	if (result != kOSReturnSuccess) {
		OSKextLog(this,
		    kOSKextLogErrorLevel |
		    kOSKextLogLoadFlag,
		    "Kext %s failed to load (0x%x).",
		    getIdentifierCString(), (int)result);
	} else if (!alreadyLoaded) {
		g0245d_trace_lit("v1078 t pre-loadedlog");
		OSKextLog(this,
		    kOSKextLogProgressLevel |
		    kOSKextLogLoadFlag,
		    "Kext %s loaded.",
		    getIdentifierCString());
		g0245d_trace_lit("v1078 u post-loadedlog");

		queueKextNotification(kKextRequestPredicateLoadNotification,
		    OSDynamicCast(OSString, bundleID.get()));
		g0245d_trace_lit("v1078 v post-notify");
	}
	g0245d_trace_lit("v1078 w pre-loadreturn");
	return result;
}
''', 1, "finish-block")

open(OKX, "w", encoding="utf-8").write(src)
print("PATCH1078 OK 9 stamps (p/q/s/r/t/u/v/w)")
