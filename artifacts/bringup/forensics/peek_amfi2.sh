#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
sed -n '93620,93670p' $T/iokit/bsddev/IOKitBSDInit.cpp
echo ====AMFI.H====
grep -n "amfi\|Entitlement" $T/libkern/libkern/amfi/amfi.h | head -20
