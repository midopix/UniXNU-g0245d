#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
grep -n "g0245d_ga_n\|g0245d_fsc\|g0245d_ent" $T/osfmk/arm/arm_init.c | head -20
sed -n "$(grep -n 'g0245d_ga_n' $T/osfmk/arm/arm_init.c | head -1 | cut -d: -f1),+6p" $T/osfmk/arm/arm_init.c
