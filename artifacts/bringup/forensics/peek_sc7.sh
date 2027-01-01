#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "AUDIT_SYSCALL_EXIT" $T/bsd/dev/arm/systemcalls.c
awk 'NR>=1 && /^unix_syscall/ {print NR": "$0}' $T/bsd/dev/arm/systemcalls.c | head
sed -n '318,340p' $T/bsd/dev/arm/systemcalls.c
echo ====2nd====
sed -n '470,500p' $T/bsd/dev/arm/systemcalls.c
