#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -rn "AUE_MOUNT\|sys_mount" $T/bsd/vfs/vfs_syscalls.c | head -10
echo "--- BINDFS in build config ---"
find $T -maxdepth 4 -name "config*.h" -o -maxdepth 4 -name "*.config" 2>/dev/null | head
grep -rn "BINDFS" $T/../ --include="*.h" --include="*.config" --include="Makefile*" --include="*.mk" 2>/dev/null | head -10
echo "--- conf/kern.mk etc ---"
ls $T/../ 2>/dev/null | head -30
