# -*- coding: utf-8 -*-
# v1077: the v1076 caller is NOT the dep loop (f) nor the IPC path (d/e).
#   Found the real one: OSKext::load() "loaded:" -> result = start();  (line 6652)
#   and right after that: sendPersonalitiesToCatalog() ->
#   gIOCatalogue->addDrivers(...).  Stamp that whole path.
OKX = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/libkern/c++/OSKext.cpp"
src = open(OKX, "r", encoding="utf-8").read()

def rep(old, new, n_expect=1, tag=""):
    global src
    n = src.count(old)
    assert n == n_expect, "anchor %s count=%d" % (tag, n)
    src = src.replace(old, new)

if "v1077 l load-before-start" in src:
    print("PATCH1077 SKIP: already applied")
    raise SystemExit(0)

# 1) around result = start() in load() "loaded:" block
rep('''loaded:
	if (isExecutable() && !flags.started) {
		if (startOpt == kOSKextExcludeNone) {
			result = start();
			if (result != kOSReturnSuccess) {
''', '''loaded:
	if (isExecutable() && !flags.started) {
		if (startOpt == kOSKextExcludeNone) {
			g0245d_trace_lit("v1077 l load-before-start");
			result = start();
			g0245d_trace_lit("v1077 h load-after-start");
			if (result != kOSReturnSuccess) {
''', 1, "loaded/start")

# 2) around sendPersonalitiesToCatalog call in load()
rep('''	if (result == kOSReturnSuccess && startMatchingOpt == kOSKextExcludeNone) {
		result = sendPersonalitiesToCatalog(true, personalityNames);
	}
''', '''	if (result == kOSReturnSuccess && startMatchingOpt == kOSKextExcludeNone) {
		g0245d_trace_lit("v1077 i before sendpers");
		result = sendPersonalitiesToCatalog(true, personalityNames);
		g0245d_trace_lit("v1077 j after sendpers");
	}
''', 1, "sendpers call")

# 3) sendPersonalitiesToCatalog entry
rep('''OSKext::sendPersonalitiesToCatalog(
	bool      startMatching,
	OSArray * personalityNames)
{
	OSReturn       result              = kOSReturnSuccess;
''', '''OSKext::sendPersonalitiesToCatalog(
	bool      startMatching,
	OSArray * personalityNames)
{
	OSReturn       result              = kOSReturnSuccess;
	g0245d_trace_lit("v1077 k sendpers in");
''', 1, "sendpers entry")

# 4) around gIOCatalogue->addDrivers
rep('''		gIOCatalogue->addDrivers(personalitiesToSend.get(), startMatching);
	}
finish:
	return result;
}
''', '''		g0245d_trace_lit("v1077 n before addDrivers");
		gIOCatalogue->addDrivers(personalitiesToSend.get(), startMatching);
		g0245d_trace_lit("v1077 o after addDrivers");
	}
	g0245d_trace_lit("v1077 m sendpers out");
finish:
	return result;
}
''', 1, "addDrivers/exit")

open(OKX, "w", encoding="utf-8").write(src)
print("PATCH1077 OK 7 stamps (l h i j k n o m)")
