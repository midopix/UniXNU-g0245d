# -*- coding: utf-8 -*-
# v1086: ring2 (1024 slots) showed:
#  - bsd_init reached pseudo-dev init, then IOFindBSDRoot (v281 fbr enter)
#  - v285/v286 register dump stamped, then waitForMatchingService(3s) entered
#  - "v281 fbr iobsd tmo" / "v291 wait done" NEVER stamped -> 3s deadline
#    never fired (timer IRQ dead: the very thing v285 was chasing)
# Actions:
#  1) persist the v285/v286 register snapshot into g0245d_tmr[0..9] so a
#     900E window read decodes them (trace_u values are not in the ring)
#  2) stamp waitForMatchingService wrapper (direct callers like IOFindBSDRoot)
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
BSD = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/bsddev/IOKitBSDInit.cpp"
IOS = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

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
    ("tmrdef",
     '''unsigned int  g0245d_ring2[1024]; /* v1085: big trace ring (last 1024 labels) */
unsigned int  g0245d_ring2_n;
''',
     '''unsigned int  g0245d_ring2[1024]; /* v1085: big trace ring (last 1024 labels) */
unsigned int  g0245d_ring2_n;
unsigned int  g0245d_tmr[16];     /* v1086: timer/GIC snapshot from IOFindBSDRoot */
'''),
], "g0245d_tmr[16]")

patch(BSD, [
    ("tmrcap",
     '''		g0245d_trace_u("v286 iar", g0245d_intid);
	}
''',
     '''		g0245d_trace_u("v286 iar", g0245d_intid);
		{
			extern "C" unsigned int g0245d_tmr[16];
			g0245d_tmr[0] = g0245d_rb_cntfrq;
			g0245d_tmr[1] = (unsigned int)__builtin_arm_rsr64("CNTV_CTL_EL0");
			g0245d_tmr[2] = g0245d_rb_gicd_ctlr;
			g0245d_tmr[3] = g0245d_rb_gicd_igrp0;
			g0245d_tmr[4] = g0245d_rb_gicc_ctlr;
			g0245d_tmr[5] = g0245d_irq_count;
			g0245d_tmr[6] = (unsigned int)__builtin_arm_rsr("DAIF");
			g0245d_tmr[7] = g0245d_intid;
			g0245d_tmr[8] = (unsigned int)__builtin_arm_rsr64("CNTVCT_EL0");
			g0245d_tmr[9] = (unsigned int)(__builtin_arm_rsr64("CNTVCT_EL0") >> 32);
			g0245d_tmr[10] = (unsigned int)__builtin_arm_rsr64("ICC_CTLR_EL1");
			g0245d_tmr[11] = (unsigned int)__builtin_arm_rsr64("ICC_PMR_EL1");
			g0245d_tmr[12] = (unsigned int)__builtin_arm_rsr64("ICC_IGRPEN1_EL1");
		}
	}
'''),
], "g0245d_tmr[0] = g0245d_rb_cntfrq")

patch(IOS, [
    ("wfms",
     '''	return IOService::waitForMatchingServiceWithToken(matching, timeout, NULL);
}
''',
     '''	IOService * r = IOService::waitForMatchingServiceWithToken(matching, timeout, NULL);
	g0245d_trace_lit(r ? "v1086 R1 wfms-got" : "v1086 R1 wfms-nil");
	return r;
}
'''),
], "v1086 R1 wfms-got")

print("PATCH1086 DONE")
