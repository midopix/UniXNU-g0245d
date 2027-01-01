# -*- coding: utf-8 -*-
# v1082: ring ends at "v1081 G8 probeCandidates-end" (4th round of
# probeCandidates, each with only early-bail G2 iterations and no
# familyMatches). probeCandidates is called from doServiceMatch (line 5325):
#   while (keepGuessing) { findDrivers -> probeCandidates ... }
# Cover the doServiceMatch loop tail / loop exit / notifier invocation / end.
IOS = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"
src = open(IOS, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    global src
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    src = src.replace(old, new)

if "v1082 I0 post probeCandidates" in src:
    print("PATCH1082 SKIP: already applied")
    raise SystemExit(0)

rep('''		matches = gIOCatalogue->findDrivers( this, &catalogGeneration );
''', '''		matches = gIOCatalogue->findDrivers( this, &catalogGeneration );
		g0245d_trace_lit("v1082 I2 post findDrivers");
''', 1, "I2")

rep('''				probeCandidates( matches );
''', '''				probeCandidates( matches );
				g0245d_trace_lit("v1082 I0 post probeCandidates");
''', 1, "I0")

rep('''		lockForArbitration();
		reRegistered = (0 != (__state[1] & kIOServiceNeedConfigState));
''', '''		g0245d_trace_lit("v1082 I1 pre keepguessing");
		lockForArbitration();
		reRegistered = (0 != (__state[1] & kIOServiceNeedConfigState));
''', 1, "I1")

rep('''	if ((0 == (__state[0] & kIOServiceInactiveState))
	    && (0 == (__state[1] & kIOServiceModuleStallState))) {
''', '''	g0245d_trace_lit("v1082 I3 loop-exit");
	if ((0 == (__state[0] & kIOServiceInactiveState))
	    && (0 == (__state[1] & kIOServiceModuleStallState))) {
''', 1, "I3")

rep('''	invokeNotifiers(&notifiers[0]);
	invokeNotifiers(&notifiers[1]);
''', '''	g0245d_trace_lit("v1082 I4 pre notifiers");
	invokeNotifiers(&notifiers[0]);
	invokeNotifiers(&notifiers[1]);
	g0245d_trace_lit("v1082 I5 post notifiers");
''', 1, "I4/I5")

rep('''	_adjustBusy( -1 );
	unlockForArbitration();
}
''', '''	_adjustBusy( -1 );
	unlockForArbitration();
	g0245d_trace_lit("v1082 I6 doServiceMatch-end");
}
''', 1, "I6")

open(IOS, "w", encoding="utf-8").write(src)
print("PATCH1082 OK I0 I1 I2 I3 I4 I5 I6")
