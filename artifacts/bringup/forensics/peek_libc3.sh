#!/bin/bash
cd $HOME/tmp/ipsw1666
F=ex2/System/DriverKit/usr/lib/system/libsystem_c_debug.dylib
/usr/bin/llvm-nm "$F" 2>&1 | wc -l
/usr/bin/llvm-nm "$F" 2>&1 | grep -i "sysexit\|exit" | head -10
file "$F" 2>/dev/null | head -2
