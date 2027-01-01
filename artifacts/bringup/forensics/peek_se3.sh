#!/bin/bash
ls -la /tmp/mount*.dis /tmp/mount.dis 2>&1 | head
head -20 /tmp/mount2.dis 2>/dev/null
grep -c "" /tmp/mount2.dis 2>/dev/null
