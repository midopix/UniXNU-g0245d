# -*- coding: utf-8 -*-
# v1075: the v1074 ring shows the boot stops right after "v237 pml result"
# (OSRuntimeInitializeCPP success) -> next is startfunc(kmod_info) in OSKext::start.
# Instrument OSKext::start: kext identifier as a label (so the ring tail text
# names the kext), plus enter/ret traces around startfunc.
OKX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/libkern/c++/OSKext.cpp"

src = open(OKX, "r", encoding="utf-8").read()
if "v1075 startfunc enter" in src:
    print("PATCH1075 SKIP: already applied")
    raise SystemExit(0)

OLD = (
"\tOSKextLogKextInfo(this, kmod_info->address, kmod_info->size, firehose_tracepoint_code_load);\n"
"\tresult = OSRuntimeInitializeCPP(this);\n"
"\tif (result == KERN_SUCCESS) {\n"
"\t\tresult = startfunc(kmod_info, kmodStartData);\n"
"\t}\n"
)
NEW = (
"\tOSKextLogKextInfo(this, kmod_info->address, kmod_info->size, firehose_tracepoint_code_load);\n"
"\t{ extern \"C\" void g0245d_trace_lit(const char *);\n"
"\t  g0245d_trace_lit(getIdentifierCString()); }\n"
"\tresult = OSRuntimeInitializeCPP(this);\n"
"\tif (result == KERN_SUCCESS) {\n"
"\t\t{ extern \"C\" void g0245d_trace(const char *);\n"
"\t\t  extern \"C\" void g0245d_trace_u(const char *, unsigned int);\n"
"\t\t  g0245d_trace(\"v1075 startfunc enter\");\n"
"\t\t  result = startfunc(kmod_info, kmodStartData);\n"
"\t\t  g0245d_trace_u(\"v1075 startfunc ret\", (unsigned int)result);\n"
"\t\t}\n"
"\t} else {\n"
"\t\t{ extern \"C\" void g0245d_trace_u(const char *, unsigned int);\n"
"\t\t  g0245d_trace_u(\"v1075 cppinit failed\", (unsigned int)result); }\n"
"\t}\n"
)
n = src.count(OLD)
assert n == 1, "OSKext anchor count=%d" % n
src = src.replace(OLD, NEW)
open(OKX, "w", encoding="utf-8").write(src)
print("PATCH1075 OK OSKext::start (identifier + startfunc brackets)")
