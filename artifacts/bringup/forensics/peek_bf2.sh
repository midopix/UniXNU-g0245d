#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n -i "bindfs" $T/bsd/vfs/vfs_conf.c
echo "--- sys_mount head ---"
grep -n "^sys_mount\|sys_mount(" $T/bsd/vfs/vfs_syscalls.c | head
grep -rn "BINDFS\|bindfs" $T/bsd/conf/*.h $T/bsd/conf/* 2>/dev/null | head -20
ls $T/bsd/vfs | head -50
