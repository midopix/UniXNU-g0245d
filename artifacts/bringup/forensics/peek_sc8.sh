#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "AUDIT_SYSCALL_EXIT" $T/bsd/dev/arm/systemcalls.c
sed -n '240,260p' $T/bsd/dev/arm/systemcalls.c
