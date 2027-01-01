#!/bin/bash
# watch1201: wait up to 12h for v1201 flash, then poll for 900E and read
cd "<win-home>/UniWork/<session>/UniWorkSpace/IM/.tmp" || exit 1
LOG=watch1201.log
DONE=autoflash/flashed-v1201.done
for i in $(seq 1 8640); do
  [ -f "$DONE" ] && break
  sleep 5
done
[ -f "$DONE" ] || { echo "$(date -Iseconds) TIMEOUT waiting flash (12h)" >> "$LOG"; exit 1; }
echo "$(date -Iseconds) flash done, waiting 900E" >> "$LOG"
sleep 20
for i in $(seq 1 600); do
  r=$(powershell -ExecutionPolicy Bypass -File pnp900e.ps1 2>/dev/null | tail -1 | tr -d '\r\n\000')
  if [ "$r" = "YES" ]; then
    echo "$(date -Iseconds) 900E seen, reading" >> "$LOG"
    sleep 3
    powershell -ExecutionPolicy Bypass -File read1201.ps1 > read1201.out 2>&1
    tr -d '\000' < read1201.out | tail -8 >> "$LOG"
    echo "$(date -Iseconds) READ_DONE" >> "$LOG"
    exit 0
  fi
  sleep 15
done
echo "$(date -Iseconds) TIMEOUT waiting 900E" >> "$LOG"
exit 1