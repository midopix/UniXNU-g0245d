#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
echo "--- files mentioning bindfs ---"
ls $T/bsd/vfs/ | grep -i bind
grep -rln "bindfs" $T/bsd/vfs/ $T/bsd/kern/*.c 2>/dev/null | head -20
echo "--- sys_mount EPERM spots ---"
grep -n "EPERM" $T/bsd/vfs/vfs_syscalls.c | head -30
echo "--- syscall 167 ---"
grep -n "167" $T/bsd/kern/syscalls.master | head -5
