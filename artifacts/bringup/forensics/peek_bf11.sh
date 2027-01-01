#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
sed -n '100,175p' $T/bsd/miscfs/bindfs/bind_vfsops.c
echo "==== 300-345 ===="
sed -n '300,345p' $T/bsd/miscfs/bindfs/bind_vfsops.c
