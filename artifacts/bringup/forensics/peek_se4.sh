#!/bin/bash
grep -n "sysexit" /tmp/mount2.dis | head
echo "--- literals 77? ---"
grep -nE "#0x4d|#77" /tmp/mount2.dis | head
echo "--- call sites of sysexit stub ---"
ST=$(grep -n "sysexit" /tmp/mount2.dis | head -1 | cut -d: -f1)
grep -n "sysexit" /tmp/mount.dis | head
