#!/bin/bash
strings $HOME/tmp/ipsw1666/ex/sbin/mount | grep -iE "bindfs|entitle" | head
strings $HOME/tmp/ipsw1666/ex/sbin/fsck | grep -iE "bindfs" | head
grep -rn "queryEntitlementBooleanWithProc" $HOME/g0245d-local/*/ 2>/dev/null | head -5
