# -*- coding: utf-8 -*-
# v1098: the v1097 report line is now visible:
#   a p85 r70 n11716 g0 f0 m8 x0
#   p=pn events, r=registerService calls (v1092 was 50 -> +20), n=ring2 count,
#   g=IOGUID code, f=IOFDisk code, m=IOMediaBSDClient code (8=suppressed),
#   x=NXSB flag.
# The 16-slot pn ring only keeps the LAST event per class, so g/f show 0
# (probe-nil from a later round) even when an earlier start succeeded.
# Record the start outcome of IOGUID / IOFDisk in dedicated globals so the
# report can show:  sg<3 ok|4 fail|0 none> sf<...>
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

src = open(ARM, "r", encoding="utf-8").read()
if "g0245d_gst" in src:
    print("SKIP", ARM)
else:
    old = "unsigned int g0245d_pn_n;\nvoid\ng0245d_pname(const char *cls, unsigned int code)\n"
    new = ("unsigned int g0245d_pn_n;\n"
           "unsigned int g0245d_gst;   /* v1098: last IOGUIDPartitionScheme startCandidate: 0 none, 3 ok, 4 fail */\n"
           "unsigned int g0245d_fst;   /* v1098: last IOFDiskPartitionScheme startCandidate */\n"
           "void\ng0245d_pname(const char *cls, unsigned int code)\n")
    c = src.count(old)
    assert c == 1, "pn_n decl anchor count=%d" % c
    src = src.replace(old, new, 1)

    old2 = '''\tp = g0245d_pin_s(p, " x");
\tp = g0245d_report_u(p, g0245d_nxsb);
\t*p = 0;
\t/* v1097 row22'''
    new2 = '''\tp = g0245d_pin_s(p, " x");
\tp = g0245d_report_u(p, g0245d_nxsb);
\t{
\t\textern unsigned int g0245d_gst, g0245d_fst;
\t\tp = g0245d_pin_s(p, " sg");
\t\tp = g0245d_report_u(p, g0245d_gst);
\t\tp = g0245d_pin_s(p, " sf");
\t\tp = g0245d_report_u(p, g0245d_fst);
\t}
\t*p = 0;
\t/* v1097 row22'''
    c = src.count(old2)
    assert c == 1, "report x anchor count=%d" % c
    src = src.replace(old2, new2)
    open(ARM, "w", encoding="utf-8").write(src)
    print("patched", ARM)

io = open(IO, "r", encoding="utf-8").read()
if "g0245d_gst" in io:
    print("SKIP", IO)
else:
    old = '''\t\t\t\t\t\tg0245d_pname(inst->getMetaClass()->getClassName(), 2u);
\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
\t\t\t\t\t\tstarted = startCandidate( inst );
\t\t\t\t\t\tg0245d_pname_res( started ? 3u : 4u );
'''
    new = '''\t\t\t\t\t\tg0245d_pname(inst->getMetaClass()->getClassName(), 2u);
\t\t\t\t\t\tg0245d_trace_lit("v1081 G5 pre startCandidate");
\t\t\t\t\t\tstarted = startCandidate( inst );
\t\t\t\t\t\tg0245d_pname_res( started ? 3u : 4u );
\t\t\t\t\t\t/* g0245d v1098: keep the last start outcome of the two partition
\t\t\t\t\t\t * schemes in dedicated globals (the pn ring rolls over). */
\t\t\t\t\t\t{
\t\t\t\t\t\t\tconst char *gcn = inst->getMetaClass()->getClassName();
\t\t\t\t\t\t\textern unsigned int g0245d_gst, g0245d_fst;
\t\t\t\t\t\t\tif (gcn && gcn[0]=='I' && gcn[1]=='O' && gcn[2]=='G' && gcn[3]=='U') {
\t\t\t\t\t\t\t\tg0245d_gst = started ? 3u : 4u;
\t\t\t\t\t\t\t}
\t\t\t\t\t\t\tif (gcn && gcn[0]=='I' && gcn[1]=='O' && gcn[2]=='F' && gcn[3]=='D') {
\t\t\t\t\t\t\t\tg0245d_fst = started ? 3u : 4u;
\t\t\t\t\t\t\t}
\t\t\t\t\t\t}
'''
    c = io.count(old)
    assert c == 1, "start anchor count=%d" % c
    io = io.replace(old, new)
    open(IO, "w", encoding="utf-8").write(io)
    print("patched", IO)
print("PATCH1098 DONE")
