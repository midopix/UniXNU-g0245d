#!/bin/bash
for L in 1640 2850 3440; do echo "=== around $L ==="; sed -n "${L},$((L+40))p" /tmp/mount2.dis; done
