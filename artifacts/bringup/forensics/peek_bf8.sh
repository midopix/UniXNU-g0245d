#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
sed -n '1011,1200p' $T/bsd/vfs/vfs_syscalls.c
