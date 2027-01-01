#!/bin/bash
T=$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work
echo "== find amfi.h =="
find "$T" -name "amfi.h" 2>/dev/null | head -4
F=$(find "$T" -name "amfi.h" 2>/dev/null | head -1)
[ -n "$F" ] && { echo "--- $F (TrustCache part)"; grep -n "TrustCache\|struct amfi\b\|queryGetTCType\|query\b\|version" "$F" | head -40; }
echo "== struct amfi 定義 =="
[ -n "$F" ] && sed -n '1,120p' "$F"
