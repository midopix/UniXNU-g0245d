#!/bin/bash
cd $HOME/tmp/ipsw1666
find ex2 -name "*libsystem_c*" -o -name "*.dylib" 2>/dev/null | head
F=$(find ex2 -name "libsystem_c_debug.dylib" | head -1)
if [ -z "$F" ]; then timeout 900 7z x -y -oex2 "096-04088-077.dmg" "System/DriverKit/usr/lib/system/libsystem_c_debug.dylib" >/dev/null 2>&1; F=ex2/System/DriverKit/usr/lib/system/libsystem_c_debug.dylib; fi
ls -la "$F"
/usr/bin/llvm-nm "$F" 2>/dev/null | grep -i "sysexit" | head
