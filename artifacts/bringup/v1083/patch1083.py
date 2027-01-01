# -*- coding: utf-8 -*-
# v1083: v1082 ring ends at "v1082 I6 doServiceMatch-end".
# doServiceMatch has 2 callers: sync path (registerService, line ~1139)
# and the _IOConfigThread::main job thread (line ~5805).
# Stamp both sites and the job-thread loop tail.
IOS = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"
src = open(IOS, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    global src
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    src = src.replace(old, new)

if "v1083 J0 pre dsm-sync" in src:
    print("PATCH1083 SKIP: already applied")
    raise SystemExit(0)

rep('''				if ((__state[1] & kIOServiceNeedConfigState)) {
					doServiceMatch( options );
				}
''', '''				if ((__state[1] & kIOServiceNeedConfigState)) {
					g0245d_trace_lit("v1083 J0 pre dsm-sync");
					doServiceMatch( options );
					g0245d_trace_lit("v1083 J1 post dsm-sync");
				}
''', 1, "J")

rep('''			case kMatchNubJob:
				nub->doServiceMatch( job->options );
				break;
''', '''			case kMatchNubJob:
				g0245d_trace_lit("v1083 K0 pre dsm-job");
				nub->doServiceMatch( job->options );
				g0245d_trace_lit("v1083 K1 post dsm-job");
				break;
''', 1, "K0/K1")

rep('''			OSSafeReleaseNULL(nub);
			OSSafeReleaseNULL(job);

			IOTakeLock( gJobsLock );
''', '''			OSSafeReleaseNULL(nub);
			OSSafeReleaseNULL(job);
			g0245d_trace_lit("v1083 K2 job-done");

			IOTakeLock( gJobsLock );
''', 1, "K2")

rep('''	} while (alive);

	if (gIOKitDebug & kIOLogConfig) {
''', '''	} while (alive);
	g0245d_trace_lit("v1083 K3 cfgthread-exit");

	if (gIOKitDebug & kIOLogConfig) {
''', 1, "K3")

rep('''		semaphore_wait( gJobsSemaphore );

		IOTakeLock( gJobsLock );
''', '''		semaphore_wait( gJobsSemaphore );
		g0245d_trace_lit("v1083 K4 job-wake");

		IOTakeLock( gJobsLock );
''', 1, "K4")

open(IOS, "w", encoding="utf-8").write(src)
print("PATCH1083 OK J0 J1 K0 K1 K2 K3 K4")
