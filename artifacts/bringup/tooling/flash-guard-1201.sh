#!/bin/bash
# flash-guard-1201: v1201 = prelink slide 修正版（-0x1005000 -> -0x1000000）
# 单实例守卫；md5 由部署脚本在拷贝镜像后写入（sed 62c03ebe1dc85c863ba8974f4f1997f7 占位）。
set -u
BASE="<win-home>/UniWork/<session>/UniWorkSpace/IM"
DIR="$BASE/.tmp/autoflash"
IMG="$BASE/v1201-boot.img"
EXPECT=62c03ebe1dc85c863ba8974f4f1997f7
VER=v1201
FB="<win-home>/WorkBuddy/2026-11-26-17-41-10/platform-tools/fastboot.exe"
ADB="<win-home>/WorkBuddy/2026-11-26-17-41-10/platform-tools/adb.exe"
LOG="$DIR/guard-$VER.log"
GUARD_LOCK="$DIR/guard.lock.d"
DONE="$DIR/flashed-$VER.done"
mkdir -p "$DIR"

if ! mkdir "$GUARD_LOCK" 2>/dev/null; then
	echo "$(date -Iseconds) 守卫已在运行（$(cat "$GUARD_LOCK/pid" 2>/dev/null)），本实例退出" | tee -a "$LOG"
	exit 1
fi
echo $$ > "$GUARD_LOCK/pid"
trap 'rm -rf "$GUARD_LOCK"' EXIT

log() { echo "$(date -Iseconds) $*" | tee -a "$LOG"; }

[ -f "$DONE" ] && { log "已有 $DONE，退出"; exit 0; }
[ -f "$IMG" ] || { log "找不到镜像 $IMG"; exit 2; }
actual=$(md5sum "$IMG" | awk '{print $1}')
[ "$actual" = "$EXPECT" ] || { log "md5 不符：$actual（期望 $EXPECT），拒绝刷"; exit 2; }
log "守卫启动：$VER md5=$actual 唯一实例 pid=$$"

while [ ! -f "$DONE" ]; do
	target=$G0245D_SERIAL
	serial=$("$FB" devices 2>/dev/null | awk -v s="$target" '$1==s && /fastboot$/{print $1; exit}')
	if [ -z "$serial" ]; then
		adbdev=$("$ADB" devices 2>/dev/null | awk -v s="$target" '$1==s && /device$/{print $1; exit}')
		if [ -n "$adbdev" ]; then
			log "检测到 adb 设备 $adbdev，尝试进 bootloader 再刷"
			"$ADB" -s "$adbdev" reboot bootloader >/dev/null 2>&1 || true
			sleep 8
		else
			sleep 1
		fi
		continue
	fi
	log "设备 $serial 进入 fastboot，刷 $VER"
	out=$("$FB" -s "$serial" flash boot "$IMG" 2>&1); code=$?
	echo "$out" | tail -6 >> "$LOG"
	if [ "$code" = 0 ] && echo "$out" | grep -q "Finished"; then
		log "flash OK（$serial），reboot"
		"$FB" -s "$serial" reboot >/dev/null 2>&1
		echo "$(date -Iseconds) $VER flashed on $serial" >> "$DONE"
		exit 0
	fi
	log "flash 失败 code=$code，不 reboot，10s 后重试"
	sleep 10
done
