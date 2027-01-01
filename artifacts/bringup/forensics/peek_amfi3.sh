#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "amfi" $T/iokit/bsddev/IOKitBSDInit.cpp | grep -v "amfi->" | grep -vi "amfi.h" | head -20
echo ====
grep -rn "amfi" $HOME/g0245d-local/kits/*/  2>/dev/null | grep -i "interface\|query\|alloc" | head -10
ls $HOME/g0245d-local/kits 2>/dev/null | head
ls $HOME/g0245d-local/patches 2>/dev/null | head
