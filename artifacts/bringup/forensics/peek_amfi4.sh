#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "extern.*amfi\|amfi_interface\|OSEntitlements;" $T/libkern/libkern/amfi/amfi.h | head
ls $T/libkern/libkern/amfi/ 2>/dev/null
grep -rn "amfi" $T/libkern/libkern/amfi/*.c* 2>/dev/null | grep -v "^.*://" | head -15
