#!/bin/bash
# deploy1201 — run in WINDOWS git-bash (NOT via wsl.exe).
set -u
T="<win-home>/UniWork/<session>/UniWorkSpace/IM/.tmp"
IM="<win-home>/UniWork/<session>/UniWorkSpace/IM"
N=1201
wsl.exe -d Ubuntu-26.04 cp $HOME/g0245d-clean/auto/v${N}-board/boot.img <win-home>/UniWork/<session>/UniWorkSpace/IM/v${N}-boot.img
sleep 1
md5=$(md5sum "$IM/v${N}-boot.img" | awk '{print $1}')
wmd5=$(wsl.exe -d Ubuntu-26.04 md5sum $HOME/g0245d-clean/auto/v${N}-board/boot.img 2>/dev/null | tr -d '\000\r' | awk '{print $1}')
echo "win-md5=$md5 wsl-md5=$wmd5"
[ "$md5" = "$wmd5" ] || { echo "MD5_MISMATCH"; exit 1; }
sed -e "s/EXPECT_MD5/$md5/" -e "s/v1072/v${N}/g" -e "s/1072/${N}/g" "$T/flash-guard-1072.sh" > "$T/flash-guard-${N}.sh"
grep -n "EXPECT=\|IMG=" "$T/flash-guard-${N}.sh" | head -3
rm -f "$IM/v1133-boot.img"
rm -rf "$T/autoflash/guard.lock.d" "$T/autoflash/flashed-v${N}.done"
echo "DEPLOY_READY md5=$md5"
