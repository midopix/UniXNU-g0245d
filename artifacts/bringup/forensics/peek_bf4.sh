#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "BINDFS\|APFS\|XNU_TARGET_OS\|LOCKER" $T/SETUP/config/config.h | head -20
sed -n '260,266p' $T/bsd/kern/syscalls.master
grep -rn "mount(" $T/bsd/vfs/vfs_syscalls.c | grep -n "^[0-9]*:mount\|^[0-9]*:int" | head
awk '/^mount\(/{print NR": "$0} /^sys_mount/{print NR": "$0}' $T/bsd/vfs/vfs_syscalls.c | head
grep -rn "AUE_MOUNT" $T/bsd/vfs/*.c $T/bsd/kern/*.c | head
