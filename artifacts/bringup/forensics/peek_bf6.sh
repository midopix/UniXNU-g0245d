#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "__mac_mount\|^mount_common" $T/bsd/vfs/vfs_syscalls.c | head
awk 'NR>=600 && NR<=1000 && /EPERM|vfs_getbytype|ENODEV|EINVAL|MNT_UNION|BINDFS/ {print NR": "$0}' $T/bsd/vfs/vfs_syscalls.c | head -40
