# -*- coding: utf-8 -*-
# v1050: stage-09 (1) DCFG.DEVSPEED=FS explicit, (2) 3s poll, (3) soft-disconnect
#        + reconnect + 3s poll, (4) unconditional ev[0..3] capture.
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

OLD = '''\tg0245d_ud_stage = 0x09u;
\td3[0xc708 / 4] = 0x1e5fu; /* DEVTEN: all non-SOF events */
\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);
\t__asm__ volatile("dsb sy");
\tg0245d_ud_pv[24] = d3[0xc704 / 4];
\tg0245d_ud_pv[25] = d3[0xc70c / 4];
\tcnt = 0;
\tfor (i = 0; i < 5000u; i++) {
\t\tv = d3[0xc40c / 4] & 0xfffcu;
\t\tif (i == 200u) {
\t\t\tg0245d_ud_pv[30] = d3[0xc704 / 4];
\t\t\tg0245d_ud_pv[31] = d3[0xc70c / 4];
\t\t\tg0245d_ud_pv[32] = v;
\t\t}
\t\tif (i == 1000u) {
\t\t\tg0245d_ud_pv[33] = v;
\t\t\tg0245d_ud_pv[34] = d3[0xc70c / 4];
\t\t\tg0245d_ud_pv[35] = d3[0xc704 / 4];
\t\t}
\t\tif (v != 0u) {
\t\t\tcnt = v;
\t\t\tbreak;
\t\t}
\t\tg0245d_ud_ms(1);
\t}
\tg0245d_ud_pv[18] = (unsigned int)cnt;
\tg0245d_ud_pv[19] = d3[0xc70c / 4];
\tg0245d_ud_pv[26] = (unsigned int)i;
\tg0245d_ud_pv[27] = d3[0xc40c / 4];
\tg0245d_ud_pv[28] = d3[0xc704 / 4];
\tg0245d_ud_pv[29] = d3[0xc70c / 4];
\tif (cnt == 0u) {
\t\tg0245d_ud_fail = 0x91u;
\t} else {
\t\tflush_dcache64((addr64_t)evpa, 0x1000u, 1);
\t\tg0245d_ud_pv[20] = ev[0];
\t\tg0245d_ud_pv[21] = ev[1];
\t\tg0245d_ud_pv[22] = ev[2];
\t\tg0245d_ud_pv[23] = ev[3];
\t}'''

NEW = '''\tg0245d_ud_stage = 0x09u;
\td3[0xc708 / 4] = 0x1e5fu; /* DEVTEN: all non-SOF events */
\tv = d3[0xc700 / 4];
\tv = (v & ~7u) | 1u; /* DCFG.DEVSPEED = 1: full speed, no HS chirp */
\td3[0xc700 / 4] = v;
\tg0245d_ud_pv[33] = v;
\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);
\t__asm__ volatile("dsb sy");
\tg0245d_ud_pv[24] = d3[0xc704 / 4];
\tg0245d_ud_pv[25] = d3[0xc70c / 4];
\tcnt = 0;
\tfor (i = 0; i < 3000u; i++) {
\t\tv = d3[0xc40c / 4] & 0xfffcu;
\t\tif (i == 500u) {
\t\t\tg0245d_ud_pv[32] = v;
\t\t\tg0245d_ud_pv[34] = d3[0xc70c / 4];
\t\t}
\t\tif (v != 0u) {
\t\t\tcnt = v;
\t\t\tbreak;
\t\t}
\t\tg0245d_ud_ms(1);
\t}
\tif (cnt == 0u) {
\t\t/* soft disconnect (clear RUN_STOP), then reconnect: new connect edge */
\t\td3[0xc704 / 4] = d3[0xc704 / 4] & ~(1u << 31);
\t\t__asm__ volatile("dsb sy");
\t\tg0245d_ud_ms(100);
\t\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);
\t\t__asm__ volatile("dsb sy");
\t\tg0245d_ud_pv[30] = d3[0xc704 / 4];
\t\tg0245d_ud_pv[31] = d3[0xc70c / 4];
\t\tfor (i = 0; i < 3000u; i++) {
\t\t\tv = d3[0xc40c / 4] & 0xfffcu;
\t\t\tif (v != 0u) {
\t\t\t\tcnt = v;
\t\t\t\ti = 3001u + i;
\t\t\t\tbreak;
\t\t\t}
\t\t\tg0245d_ud_ms(1);
\t\t}
\t\tif (cnt == 0u) {
\t\t\ti = 6000u;
\t\t}
\t}
\tg0245d_ud_pv[18] = (unsigned int)cnt;
\tg0245d_ud_pv[19] = d3[0xc70c / 4];
\tg0245d_ud_pv[26] = (unsigned int)i;
\tg0245d_ud_pv[27] = d3[0xc40c / 4];
\tg0245d_ud_pv[28] = d3[0xc704 / 4];
\tg0245d_ud_pv[29] = d3[0xc70c / 4];
\tif (cnt != 0u) {
\t\tflush_dcache64((addr64_t)evpa, 0x1000u, 1);
\t}
\tg0245d_ud_pv[20] = ev[0];
\tg0245d_ud_pv[21] = ev[1];
\tg0245d_ud_pv[22] = ev[2];
\tg0245d_ud_pv[23] = ev[3];
\tif (cnt == 0u) {
\t\tg0245d_ud_fail = 0x91u;
\t}'''

assert src.count(OLD) == 1, "v1049 stage-09 block not found"
src = src.replace(OLD, NEW)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1050 OK: DEVSPEED=FS, disconnect/reconnect cycle, unconditional ev capture")
