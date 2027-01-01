# -*- coding: utf-8 -*-
# v1089: md0 mystery.  bsdiag showed IOBlockStorageDriver fully probing all
# three NativeUfsBlock providers (remov/media/size/maxblock/wp all x3, I/O
# flowing), yet count_class("IOMedia")==0 (serviceMatching = registered-only).
# Instrument OUR IOService::registerService to record every registered
# service's class name: total count, last-8 names, last-8 storage-related
# names, and ring-stamp the storage ones.  This tells us whether an IOMedia
# (or a subclass) ever reached registration.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
IO = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/iokit/Kernel/IOService.cpp"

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
    ("rsdef",
     '''unsigned int g0245d_bsdiag[16];     /* v1088: NativeUfsBlock kext-call counters */
''',
     '''unsigned int g0245d_bsdiag[16];     /* v1088: NativeUfsBlock kext-call counters */
char         g0245d_rs_tail[8][24];   /* v1089: last 8 registerService class names */
char         g0245d_rs_md[8][24];     /* v1089: last 8 storage-related names */
unsigned int g0245d_rs_n;             /* v1089: total registerService calls */
unsigned int g0245d_rs_mdn;           /* v1089: storage-related registrations */
static unsigned int
g0245d_str_has(const char *s, const char *kw)
{
\tunsigned int i, j;
\tfor (i = 0; s[i] != 0; i++) {
\t\tfor (j = 0; kw[j] != 0 && s[i + j] == kw[j]; j++) { }
\t\tif (kw[j] == 0) { return 1; }
\t}
\treturn 0;
}
void
g0245d_rs_note(const char *cls)
{
\tunsigned int slot;
\tunsigned int k;
\tif (cls == 0) { return; }
\tslot = g0245d_rs_n & 7u;
\tfor (k = 0; k < 23u && cls[k] != 0; k++) { g0245d_rs_tail[slot][k] = cls[k]; }
\tg0245d_rs_tail[slot][k] = 0;
\tg0245d_rs_n++;
\tif (g0245d_str_has(cls, "Media") || g0245d_str_has(cls, "Scheme")
\t    || g0245d_str_has(cls, "APFS") || g0245d_str_has(cls, "Storage")
\t    || g0245d_str_has(cls, "Block")) {
\t\tslot = g0245d_rs_mdn & 7u;
\t\tfor (k = 0; k < 23u && cls[k] != 0; k++) { g0245d_rs_md[slot][k] = cls[k]; }
\t\tg0245d_rs_md[slot][k] = 0;
\t\tg0245d_rs_mdn++;
\t\tg0245d_trace_lit(cls);   /* ring2 stamp with the class name */
\t}
}
'''),
], "g0245d_rs_note")

patch(IO, [
    ("decl",
     '''extern "C" void g0245d_trace_lit(const char *label);
''',
     '''extern "C" void g0245d_trace_lit(const char *label);
extern "C" void g0245d_rs_note(const char *cls);
'''),
    ("regsvc",
     '''IOService::registerService( IOOptionBits options )
{
\tOSDataAllocation<char> pathBuf;
''',
     '''IOService::registerService( IOOptionBits options )
{
\tg0245d_rs_note(getMetaClass()->getClassName());
\tOSDataAllocation<char> pathBuf;
'''),
], "g0245d_rs_note(getMetaClass()")

print("PATCH1089 DONE")
