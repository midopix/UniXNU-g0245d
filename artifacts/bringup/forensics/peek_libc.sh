#!/bin/bash
cd $HOME/tmp/ipsw1666
grep -i "libsystem_c" l077.txt | head -5
timeout 1200 7z x -y -oex2 "096-04088-077.dmg" "usr/lib/system/libsystem_c.dylib" >/dev/null 2>&1
ls -la ex2/usr/lib/system/ 2>/dev/null | head
