# -*- coding: utf-8 -*-
# v1152: dyld4 CacheFinder opens the DYLD_SHARED_CACHE_DIR value DIRECTLY with
# open() - it must be the cache FILE, not the containing directory.  v1151
# passed ".../com.apple.dyld" (dir) and dyld kept a directory fd -> "no dyld
# cache".  Point the env at dyld_shared_cache_arm64 itself.
T = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work"
EX = T + "/bsd/kern/kern_exec.c"
e = open(EX, "r", encoding="utf-8").read()
old = '''			snprintf(pathbuf, sizeof(pathbuf),
			    "DYLD_SHARED_CACHE_DIR=%s/System/Library/Caches/com.apple.dyld", mps[m]);'''
new = '''			snprintf(pathbuf, sizeof(pathbuf),
			    "DYLD_SHARED_CACHE_DIR=%s/System/Library/Caches/com.apple.dyld/dyld_shared_cache_arm64", mps[m]);'''
assert e.count(old) == 1, e.count(old)
e = e.replace(old, new)
open(EX, "w", encoding="utf-8").write(e)
print("PATCH1152 DONE")
