# -*- coding: utf-8 -*-
# v1084: v1083 ring ends at "v1083 K3 cfgthread-exit" (matching job queue drained,
# config threads exited, nothing after). Plan:
#  A) publish bsd checkpoints into pv[124..127] from g0245d_his so every read
#     shows the bsd_init progress counter + boot/pid1 max + exec stage
#  B) stamp the "wait for resource/service" path:
#     IOService::waitForService -> waitForMatchingService -> wfmsWithToken
#     (checkResource -> waitForService(table) is called while a nub stalls
#      for a resource it needs)
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IOS = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

def patch(path, subs, marker):
    src = open(path, "r", encoding="utf-8").read()
    if marker in src:
        print("SKIP %s (already)" % path)
        return
    for tag, old, new, n in subs:
        c = src.count(old)
        assert c == n, "anchor %s count=%d" % (tag, c)
        src = src.replace(old, new)
    open(path, "w", encoding="utf-8").write(src)
    print("patched", path)

patch(ARM, [
    ("him",
     '''	g0245d_ud_pv[118] = (unsigned int)(unsigned long)label;
''',
     '''	{
		extern unsigned int g0245d_ckpt;
		extern unsigned int g0245d_boot_max, g0245d_pid1_max, g0245d_exec_stage;
		g0245d_ud_pv[124] = g0245d_ckpt;
		g0245d_ud_pv[125] = g0245d_boot_max;
		g0245d_ud_pv[126] = g0245d_pid1_max;
		g0245d_ud_pv[127] = g0245d_exec_stage;
	}
	g0245d_ud_pv[118] = (unsigned int)(unsigned long)label;
''', 1),
], "v1084 pv124 ckpt")

patch(IOS, [
    ("W0/W1",
     '''	result = waitForMatchingService(matching, timeoutNS);

	matching->release();
''',
     '''	g0245d_trace_lit("v1084 W0 waitForService-in");
	result = waitForMatchingService(matching, timeoutNS);
	g0245d_trace_lit(result ? "v1084 W1 waitForService-got" : "v1084 W1 waitForService-nil");

	matching->release();
''', 1),
    ("W2",
     '''	bool ret;

	resourcesProp = copyProperty( gIOResourceMatchKey );
''',
     '''	bool ret;

	g0245d_trace_lit("v1084 W2 addNeededResource");
	resourcesProp = copyProperty( gIOResourceMatchKey );
''', 1),
    ("W3",
     '''	cancelArgs.canceled = false;

#if DEBUG || DEVELOPMENT
''',
     '''	cancelArgs.canceled = false;
	g0245d_trace_lit("v1084 W3 wfmsToken-in");

#if DEBUG || DEVELOPMENT
''', 1),
], "v1084 W0 waitForService-in")

print("PATCH1084 DONE (A pv124-127 + B W0 W1 W2 W3)")
