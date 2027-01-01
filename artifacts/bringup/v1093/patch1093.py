# -*- coding: utf-8 -*-
# v1093: v1092 proved the whole-media GPT is valid and IOGUIDPartitionScheme
# probe HITS (scan succeeds), but IOMediaBSDClient -- which wins the start race
# by probe score -- hangs inside its start() forever (never reaches
# registerService).  Its stuck thread starves all later startCandidate rounds
# for the whole media, so the partition scheme NEVER starts and no slice IOMedia
# is published -> root wait forever.  Fix for now: suppress the client at the
# probe stage in OUR IOService::probeCandidates (it only builds /dev nodes,
# which root attach does not need) so IOGUIDPartitionScheme starts first and
# publishes the APFS slice.
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

src = open(IO, "r", encoding="utf-8").read()
if "v1093 MBSC suppressed" in src:
    print("SKIP", IO)
else:
    old = '''				g0245d_pname(inst->getMetaClass()->getClassName(), 5u);
				newInst = inst->probe( this, &score );
				inst->detach( this );
				g0245d_pname_res( newInst ? 1u : 0u );
				g0245d_trace_lit( newInst ? "v1091 P2 probe-hit" : "v1091 P1 probe-nil" );
'''
    new = '''				g0245d_pname(inst->getMetaClass()->getClassName(), 5u);
				newInst = inst->probe( this, &score );
				inst->detach( this );
				g0245d_pname_res( newInst ? 1u : 0u );
				/* g0245d v1093: IOMediaBSDClient::start never returns in this
				 * bring-up (blocks the whole startCandidate pipeline); it only
				 * creates /dev nodes which root attach does not need.  Force
				 * its probe result to nil so the partition scheme wins the
				 * start phase and slice media get published. */
				if ( newInst && g0245d_is_mbsc(inst->getMetaClass()->getClassName()) ) {
					newInst = 0;
					g0245d_pname_res( 8u );
					g0245d_trace_lit( "v1093 MBSC suppressed" );
				}
				g0245d_trace_lit( newInst ? "v1091 P2 probe-hit" : "v1091 P1 probe-nil" );
'''
    assert src.count(old) == 1, "probe anchor count=%d" % src.count(old)
    src = src.replace(old, new)

    # helper before probeCandidates' first use -- attach to the extern decls
    old2 = '''extern "C" void g0245d_pname(const char *cls, unsigned int code);
extern "C" void g0245d_pname_res(unsigned int code);
'''
    new2 = '''extern "C" void g0245d_pname(const char *cls, unsigned int code);
extern "C" void g0245d_pname_res(unsigned int code);
static inline bool g0245d_is_mbsc(const char *cn)
{
	/* IOMediaBSDClient only; IOMedia itself never probes as a candidate. */
	if (cn == 0) { return false; }
	if (cn[0] != 'I' || cn[1] != 'O' || cn[2] != 'M' || cn[3] != 'e') { return false; }
	if (cn[4] != 'd' || cn[5] != 'i' || cn[6] != 'a' || cn[7] != 'B') { return false; }
	if (cn[8] != 'S' || cn[9] != 'D') { return false; }
	return true;
}
'''
    assert src.count(old2) == 1, "decl anchor count=%d" % src.count(old2)
    src = src.replace(old2, new2)

    open(IO, "w", encoding="utf-8").write(src)
    print("patched", IO)
print("PATCH1093 DONE")
