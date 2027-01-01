#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
ls $T/bsd/miscfs/bindfs/ 2>/dev/null
grep -rn "EPERM" $T/bsd/miscfs/bindfs/*.c 2>/dev/null | head -20
echo "--- mount_common rest EPERM ---"
awk 'NR>=1400 && NR<=1720 && (/EPERM/ || /VFS_MOUNT/ || /mac_mount_check/ || /error = E/) {print NR": "$0}' $T/bsd/vfs/vfs_syscalls.c | head -30
echo "--- BINDFS defined? ---"
grep -rn "define BINDFS\|BINDFS 1\|opt_bindfs\|BINDFS" $T/bsd/conf/* $T/SETUP/config/* 2>/dev/null | head -10
echo "--- build config search ---"
find $T/.. -maxdepth 3 -name "*.h" -newer $T/bsd/conf/files 2>/dev/null | head
