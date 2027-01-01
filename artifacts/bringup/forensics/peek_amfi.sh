#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -rn "queryEntitlementBooleanWithProc" $T --include="*.cpp" --include="*.c" --include="*.h" -l | head
echo ---
grep -rn "class AppleMobileFileIntegrity\|AppleMobileFileIntegrity \*amfi\|amfi =" $T --include="*.cpp" --include="*.h" | head -10
echo ---
grep -rn "amfi = " $T/iokit/bsddev/IOKitBSDInit.cpp | head -5
