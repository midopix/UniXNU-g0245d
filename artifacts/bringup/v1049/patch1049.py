# -*- coding: utf-8 -*-
# v1049: stage-09 event-wait diagnosis: enable all non-SOF device events,
#        poll up to 5 s, record DCTL/DSTS/GEVNTCOUNT timeline in pv[24..35].
ARM = "$HOME/g0245d-clean/UniXNU-runtime/out/g0245d/ios-16.5-20F66/g0245d/tree/.cache/xnu-work/osfmk/arm/arm_init.c"
src = open(ARM, "r", encoding="utf-8").read()

OLD = '''\tg0245d_ud_stage = 0x09u;
\td3[0xc704 / 4] = d3[0xc704 / 4] | (1u << 31);
\t__asm__ volatile("dsb sy");
\tcnt = 0;
\tfor (i = 0; i < 800u; i++) {
\t\tv = d3[0xc40c / 4] & 0xffffu;
\t\tif (v != 0u) {
\t\t\tcnt = v;
\t\t\tbreak;
\t\t}
\t\tg0245d_ud_ms(1);
\t}
\tg0245d_ud_pv[18] = (unsigned int)cnt;
\tg0245d_ud_pv[19] = d3[0xc70c / 4];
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

assert src.count(OLD) == 1, "v1048 stage-09 block not found"
src = src.replace(OLD, NEW)

open(ARM, "w", encoding="utf-8").write(src)
print("PATCH1049 OK: DEVTEN=0x1e5f, 5s poll, timeline pv[24..35]")
